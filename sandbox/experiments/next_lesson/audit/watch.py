"""Read one matched pair without PyTorch. Example: python -B watch.py 47 1"""
import json
from pathlib import Path
import sys

seed, repeat = map(int,sys.argv[1:] or ['47','1'])
rows = (Path(__file__).parent/'twins.jsonl').read_text(encoding='utf8').splitlines()
r = next((r for r in map(json.loads,rows) if (r['seed'],r['repeat'])==(seed,repeat)),None)
if not r:
    sys.exit('Choose a seed (11, 29, 47) and repeat (0 to 3).')
print(f"Seed {seed}, split {repeat}. Both worlds have {r['errors']} review errors before repair.")
for t in r['twins']:
    print('Persistent change at', t['active'])
    for policy in ('fit','review'):
        a=t[policy]
        print(f"  {policy:6}  first {a['first'][0]} -> {a['first'][1]}   final {a['routes']}   {a['total']}/16 fresh")
print('A = keep the original, B = reroute to an old expert, v = retain the trial for v.')
