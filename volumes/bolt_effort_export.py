"""Export representative exact/field evidence traces to the site replay."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
archive = json.loads((ROOT / 'volumes/results/bolt_effort_replay_20261211.json').read_text())
boundary = json.loads((ROOT / 'volumes/results/bolt_effort_boundaries_20261211.json').read_text())
items = []
for name in ('normal_noisy_11', 'slick_noisy_11'):
    row = next(r for r in archive['rows'] if r['name']==name and r['seed']==1 and r['density']==1 and r['placement']==11)
    items.append(dict(name=name, source='BOLT twin recording', high=row['input'], fresh=row['fresh'],
                      field=row['output'], charge=row['exact_charge'], held=row['exact_held']))
for name in ('brief', 'separated', 'reset'):
    row = next(r for r in boundary['rows'] if r['name']==name and r['seed']==1 and r['density']==1 and r['placement']==11 and r['sign']==1)
    case = next(c for c in boundary['cases'] if c['name']==name and c['sign']==1)
    length = len(row['exact'])
    items.append(dict(name=name, source='synthetic boundary', high=case['high'][:length], fresh=case['fresh'][:length],
                      field=row['output'][:length], charge=[float(v[1]) for v in row['exact']],
                      held=[v[2] for v in row['exact']]))
path = ROOT / 'docs/energy/results/bolt_effort_replay_20261211.json'
with path.open('x', encoding='utf-8') as f: json.dump(items, f, separators=(',', ':'), allow_nan=False)
print('exported', len(items), 'recordings to', path)
