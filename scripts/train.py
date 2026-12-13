"""Bounded original TinyStories full fine-tuning; no constrained decoding or lookup."""
import argparse, hashlib, json, random, re, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'vendor/llama2c'))
import torch
import sentencepiece as spm
from model import Transformer, ModelArgs

def save_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')

def parse_input(text):
    s=text.strip()
    if not re.fullmatch(r'[0-9]{1,3}',s) or not 0 <= int(s) <= 255:
        raise ValueError('Expected decimal integer 0..255')
    return int(s)

def build_data():
    nums=list(range(256)); random.Random(2026).shuffle(nums)
    splits={'train':nums[:192], 'validation':nums[192:224], 'test':nums[224:]}
    out={}
    for split, values in splits.items():
        out[split]=[{'number':n,'prompt':p,'target':format(n,'08b')} for n in sorted(values)
                    for p in (f'D{n}=', f'D{n:03d}=', f'D {n} =')]
        # Deduplicate equal canonical/zero-padded strings for 3-digit numbers.
        out[split]=list({r['prompt']:r for r in out[split]}.values())
        (ROOT/f'data/{split}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in out[split]))
    for a,b in [('train','validation'),('train','test'),('validation','test')]:
        assert not set(splits[a]) & set(splits[b])
        assert not {r['prompt'] for r in out[a]} & {r['prompt'] for r in out[b]}
    allrows=sum(out.values(),[])
    (ROOT/'data/deployment_all256.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in allrows))
    save_json(ROOT/'data/manifest.json',{'seed':2026,'number_splits':splits,'counts':{k:len(v) for k,v in out.items()},'number_overlap':0,'prompt_overlap':0,'deployment_warning':'All 256 numbers seen; not a generalization experiment'})
    return out

class Engine:
    def __init__(self, checkpoint):
        c=torch.load(checkpoint,map_location='cpu',weights_only=True)
        self.args=dict(c['model_args']); self.args['max_seq_len']=32; self.args['dropout']=0.0
        self.model=Transformer(ModelArgs(**self.args))
        self.model.load_state_dict({k.removeprefix('_orig_mod.'):v for k,v in c['model'].items()})
        self.sp=spm.SentencePieceProcessor(model_file=str(ROOT/'models/original/tok512.model'))
        assert self.sp.vocab_size()==self.args['vocab_size']==512
    def prefix(self,p): return [self.sp.bos_id()]+self.sp.encode(p)
    @torch.inference_mode()
    def generate(self,prompts):
        self.model.eval(); outputs=[None]*len(prompts)
        groups={}
        for i,p in enumerate(prompts): groups.setdefault(len(self.prefix(p)),[]).append(i)
        for indices in groups.values():
            x=torch.tensor([self.prefix(prompts[i]) for i in indices]); tokens=[[] for _ in indices]; done=[False]*len(indices)
            for _ in range(12):
                nxt=self.model(x)[:,-1,:].argmax(-1)
                x=torch.cat((x,nxt[:,None]),dim=1)
                for j,t in enumerate(nxt.tolist()):
                    if not done[j]:
                        tokens[j].append(t); done[j]=t==self.sp.eos_id()
                if all(done): break
            for j,i in enumerate(indices):
                outputs[i]={'raw':self.sp.decode([t for t in tokens[j] if t!=self.sp.eos_id()]),'tokens':tokens[j],'eos':done[j]}
        return outputs

def evaluate(e,rows):
    start=time.perf_counter(); pred=[]
    for k in range(0,len(rows),64): pred+=e.generate([r['prompt'] for r in rows[k:k+64]])
    elapsed=time.perf_counter()-start; exact=bits=invalid=0; details=[]
    for r,p in zip(rows,pred):
        valid=bool(re.fullmatch('[01]{8}',p['raw'])) and p['eos']
        invalid+=not valid; exact+=valid and p['raw']==r['target']
        bits+=sum(a==b for a,b in zip(p['raw'],r['target'])) if valid else 0
        details.append(dict(**r,**p,valid=valid))
    return {'samples':len(rows),'exact_accuracy':exact/len(rows),'bit_accuracy_invalid_as_zero':bits/(8*len(rows)),'invalid_rate':invalid/len(rows),'batch_evaluation_seconds':elapsed},details

def tensors(e,rows):
    seq=[]; labels=[]
    for r in rows:
        p=e.prefix(r['prompt']); target=e.sp.encode(r['target'])+[e.sp.eos_id()]
        assert e.sp.decode(e.sp.encode(r['target']))==r['target']
        assert e.sp.unk_id() not in p+target
        assert len(p+target)<=32
        s=p+target; seq.append(s[:-1]); labels.append([-1]*(len(p)-1)+target)
    X=torch.zeros((len(rows),max(map(len,seq))),dtype=torch.long); Y=torch.full_like(X,-1)
    for i,(x,y) in enumerate(zip(seq,labels)): X[i,:len(x)]=torch.tensor(x);Y[i,:len(y)]=torch.tensor(y)
    return X,Y

def train(e,rows,seconds,name,val=None):
    X,Y=tensors(e,rows); opt=torch.optim.AdamW(e.model.parameters(),lr=.002,weight_decay=.01)
    start=time.perf_counter();step=0;hist=[];best=float('inf')
    VX,VY=tensors(e,val) if val else (None,None)
    while time.perf_counter()-start<seconds and step<4000:
        e.model.train(); idx=torch.randint(len(rows),(64,)); e.model(X[idx],Y[idx]); loss=e.model.last_loss
        opt.zero_grad(set_to_none=True);loss.backward();torch.nn.utils.clip_grad_norm_(e.model.parameters(),1);opt.step();step+=1
        if step%100==0:
            e.model.eval()
            with torch.inference_mode():
                if val: e.model(VX,VY); score=float(e.model.last_loss)
                else: score=float(loss.detach())
            row={'step':step,'loss':float(loss.detach()),'selection_loss':score,'seconds':time.perf_counter()-start};hist.append(row);print(name,row,flush=True)
            if score<best:
                best=score; torch.save({'model':e.model.state_dict(),'model_args':e.args,'step':step,'source_sha256':hashlib.sha256((ROOT/'models/original/stories260K.pt').read_bytes()).hexdigest()},ROOT/f'models/{name}.pt')
    if not (ROOT/f'models/{name}.pt').exists():
        torch.save({'model':e.model.state_dict(),'model_args':e.args,'step':step},ROOT/f'models/{name}.pt')
    save_json(ROOT/f'results/{name}_training.json',{'steps':step,'seconds':time.perf_counter()-start,'history':hist,'selection':'validation loss' if val else 'training loss; all numbers seen'})
    return Engine(ROOT/f'models/{name}.pt')

def main():
    p=argparse.ArgumentParser();p.add_argument('--general-seconds',type=int,default=150);p.add_argument('--deployment-seconds',type=int,default=180);a=p.parse_args()
    torch.set_num_threads(4);torch.manual_seed(42);data=build_data();e=Engine(ROOT/'models/original/stories260K.pt')
    tensors(e,sum(data.values(),[]))
    save_json(ROOT/'results/tokenizer.json',{'vocab':512,'unchanged':True,'unknown_tokens':0,'context':32,'examples':{p:e.prefix(p) for p in ['D0=','D255=','D 128 =']},'target_tokens':e.sp.encode('10101010'),'model_args':e.args,'parameters':sum(p.numel() for p in e.model.parameters())})
    results={'environment':{'torch':torch.__version__,'device':'WSL Ubuntu CPU','threads':4},'decoding':'full-vocabulary greedy autoregressive, EOS required, max_new_tokens=12, no binary fallback'}
    results['before'],details=evaluate(e,data['test']);save_json(ROOT/'results/before_predictions.json',details);save_json(ROOT/'results/metrics.json',results)
    e=train(e,data['train'],a.general_seconds,'generalization',data['validation'])
    results['after_unseen_test'],details=evaluate(e,data['test']);save_json(ROOT/'results/unseen_predictions.json',details)
    results['validation'],_=evaluate(e,data['validation']);save_json(ROOT/'results/metrics.json',results)
    e=Engine(ROOT/'models/original/stories260K.pt')
    e=train(e,sum(data.values(),[]),a.deployment_seconds,'deployment')
    results['deployment_seen_all256'],details=evaluate(e,sum(data.values(),[]));save_json(ROOT/'results/deployment_predictions.json',details)
    # Warm single-request wall time, tokenization and decoding included; no GPU.
    e.generate(['D42=']); times=[]
    for n in range(20):
        t=time.perf_counter();e.generate([f'D{n}=']);times.append((time.perf_counter()-t)*1000)
    results['single_request_ms']={'mean':sum(times)/len(times),'min':min(times),'max':max(times),'samples':20}
    results['checkpoint_bytes']={n:(ROOT/f'models/{n}.pt').stat().st_size for n in ['generalization','deployment']}
    save_json(ROOT/'results/metrics.json',results);print(json.dumps(results,indent=2),flush=True)
if __name__=='__main__': main()
