"""Independent offline oracle and cross-runtime parity checks; never used by firmware."""
import csv,json
from train import ROOT,save_json,parse_input
reference=json.loads((ROOT/'results/int8_canonical_reference.json').read_text())['predictions']
rows=list(csv.reader((ROOT/'results/native_predictions.csv').read_text().splitlines()))
assert len(rows)==256
exact=bits=invalid=parity=0;times=[]
for row,p in zip(rows,reference):
    n=int(row[0]);raw=row[1];valid=row[2]=='1';expected=format(n,'08b')
    assert n==p['number']
    exact+=valid and raw==expected;invalid+=not valid
    bits+=sum(a==b for a,b in zip(raw,expected)) if valid else 0
    parity+=(raw==p['raw'] and valid==p['valid']);times.append(float(row[3]))
tests=[]
for s in ['-1','256','999','1.5','abc','','0x10','1e2','12x','0000','+1']:
    try:parse_input(s);raise AssertionError(s)
    except ValueError:tests.append(s)
for s,n in [('0',0),('255',255),(' 42 ',42),('007',7)]:assert parse_input(s)==n
metric={'environment':'native C++ x86_64 WSL CPU, NOT Pico 2','samples':256,'exact_accuracy':exact/256,'bit_accuracy_invalid_as_zero':bits/2048,'invalid_rate':invalid/256,'pytorch_int8_dequantized_output_agreement':parity/256,'single_request_ms':{'mean':sum(times)/256,'min':min(times),'max':max(times)},'rejected_python_inputs':tests}
save_json(ROOT/'results/native_metrics.json',metric);print(json.dumps(metric,indent=2))
assert parity==256,'Native / PyTorch mismatch requires investigation'
