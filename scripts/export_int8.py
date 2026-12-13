"""Per-row symmetric INT8; norms FP32. Export actual trained weights, never answers."""
import json, sys
from pathlib import Path
import numpy as np
import torch
from train import ROOT, Engine, evaluate, save_json
torch.set_num_threads(4)
e=Engine(ROOT/'models/deployment.pt')
assert e.args['dim']==64 and e.args['n_layers']==5 and e.args['n_heads']==8 and e.args['n_kv_heads']==4
assert tuple(e.model.layers[0].feed_forward.w1.weight.shape)==(172,64)
out=ROOT/'firmware/model_data.h'; lines=['#pragma once','#include <stdint.h>','struct QMatrix { const int8_t* data; const float* scale; int rows, cols; };']
blob=bytearray(); sizes={}; matrices={}; norms={}
def floats(a): return ','.join(format(float(x),'.9e')+'f' for x in a)
with torch.no_grad():
    for name,p in e.model.named_parameters():
        key=name.replace('.','_'); a=p.detach().numpy()
        if a.ndim==2:
            scale=np.maximum(np.abs(a).max(axis=1)/127,1e-12).astype('<f4')
            q=np.clip(np.rint(a/scale[:,None]),-127,127).astype('i1')
            lines += [f'alignas(4) static const int8_t {key}_q[]={{'+','.join(map(str,q.ravel()))+'};',f'static const float {key}_s[]={{'+floats(scale)+'};',f'static const QMatrix {key}={{{key}_q,{key}_s,{a.shape[0]},{a.shape[1]}}};']
            blob.extend(q.tobytes());blob.extend(scale.tobytes()); matrices[name]=key
            p.copy_(torch.from_numpy(q.astype('f4')*scale[:,None]))
            sizes[name]=q.nbytes+scale.nbytes
        else:
            lines += [f'static const float {key}[]={{'+floats(a)+'};']; blob.extend(a.astype('<f4').tobytes());norms[name]=key;sizes[name]=a.nbytes
lines += ['struct LayerWeights { const float *attnorm, *ffnnorm; QMatrix wq,wk,wv,wo,w1,w2,w3; };','static const LayerWeights layer_weights[]={']
for i in range(5):
    k=f'layers_{i}_'
    lines += ['{'+','.join([k+'attention_norm_weight',k+'ffn_norm_weight']+[k+'attention_'+n+'_weight' for n in ['wq','wk','wv','wo']]+[k+'feed_forward_'+n+'_weight' for n in ['w1','w2','w3']])+'},']
lines += ['};']
sp=e.sp
digits=[sp.encode(str(n))[-1] for n in range(10)]
for n in range(256):
    assert e.prefix(f'D{n}=')==[sp.bos_id(),410,455]+[digits[int(c)] for c in str(n)]+[64]
lines += ['static const int digit_tokens[10]={'+','.join(map(str,digits))+'};',f'static constexpr int TOKEN_BOS={sp.bos_id()}, TOKEN_EOS={sp.eos_id()}, TOKEN_SPACE=410;']
out.write_text('\n'.join(lines));(ROOT/'models/deployment_int8.bin').write_bytes(blob)
save_json(ROOT/'models/deployment_int8_layout.json',{'format':'ordered tensors; matrix int8 row-major followed by fp32 row scales; norms fp32','ordered_tensor_bytes':sizes,'bytes':len(blob),'header':'firmware/model_data.h'})
rows=[json.loads(s) for s in (ROOT/'data/deployment_all256.jsonl').read_text().splitlines()]
metric,preds=evaluate(e,rows);save_json(ROOT/'results/int8_dequantized_metrics.json',metric)
canonical=[{'number':n,'prompt':f'D{n}=','target':format(n,'08b')} for n in range(256)]
metric,preds=evaluate(e,canonical);save_json(ROOT/'results/int8_canonical_reference.json',{'metrics':metric,'predictions':preds})
print(json.dumps({'bytes':len(blob),'metrics':metric}),flush=True)
