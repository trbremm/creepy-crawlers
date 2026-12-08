"""Export trained Turing-machine volumes for the site page docs/tm/ (weights only; the page rebuilds the links from the point positions).
  python tm/export_web.py   -> docs/tm/weights.js"""
import os, re, sys, json, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tm


def pack(sd):
    return {k: [round(float(x), 5) for x in v.reshape(-1).tolist()] for k, v in sd.items()}


out = {}
for name in os.environ.get('NETS', 'tm_b_s1').split(','):
    sd = torch.load(f'{HERE}/runs/{name}.pt', map_location='cpu')['state']
    key = re.sub(r'_s\d+(_v\d+)?$', '', name) if name.startswith('tmrib') else name   # tmrib_tape, tmrib_head
    out[key] = dict(K=tm.K, D=tm.D, nin=sd['gin'].shape[-1], nout=sd['ro'].shape[-1], **pack(sd))
os.makedirs(f'{HERE}/../docs/tm', exist_ok=True)
open(f'{HERE}/../docs/tm/weights.js', 'w').write('// trained weights exported by tm/export_web.py\nconst TM_NETS = ' + json.dumps(out, separators=(',', ':')) + ';\n')
print({k: len(json.dumps(v)) for k, v in out.items()})
