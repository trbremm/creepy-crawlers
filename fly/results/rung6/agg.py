"""Rung 6 summary: python fly/results/rung6/agg.py -> per log: {adder+seed: (worlds, mean fruit, mean crashes)} (logs are fly.py eval stdout)."""
import json, glob, collections, os
D = os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(f'{D}/fr_*.log')):
    rows = [json.loads(l.split('} ')[0] + '}') for l in open(f) if l.startswith('{')]
    agg = collections.defaultdict(list)
    for r in rows: agg[(r['adder'], r['seed'])].append(r)
    print(os.path.basename(f)[3:-4], {f'{a}{s}': (len(v), round(sum(x['eaten'] for x in v) / len(v), 1), round(sum(x['crashes'] for x in v) / len(v), 1)) for (a, s), v in agg.items()})
