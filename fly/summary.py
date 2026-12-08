"""Summarise fly/results/fly_eval_*.json: fruit per 20 s world (mean, min-max over worlds) and crashes, per controller, seed and density.
  python fly/summary.py [TAG ...]   -> prints a table, writes fly/results/summary.json"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
files = sys.argv[1:] or sorted(glob.glob(f'{HERE}/results/fly_eval_*.json'))
rows = []
for fn in files:
    fn = fn if fn.endswith('.json') else f'{HERE}/results/fly_eval_{fn}.json'
    for r in json.load(open(fn))['rows']: rows.append(dict(file=os.path.basename(fn), **r))
groups = {}
for r in rows: groups.setdefault((r['file'].replace('fly_eval_', '').replace('.json', ''), r['adder'], r['eye'], r['seed'], r['m']), []).append(r)
out = []
for k, g in sorted(groups.items()):
    e = np.array([r['eaten'] for r in g]); c = sum(r['crashes'] for r in g)
    out.append(dict(tag=k[0], adder=k[1], eye=k[2], seed=k[3], m=k[4], worlds=len(g), eaten_mean=round(float(e.mean()), 1), eaten_min=int(e.min()), eaten_max=int(e.max()), crashes=c))
    print(f"{k[0]:18s} {k[1]:6s} eye {k[2]:8s} seed {k[3]} m {k[4]:<4g} worlds {len(g):2d}  fruit {e.mean():5.1f} ({e.min()}-{e.max()})  crashes {c}")
json.dump(out, open(f'{HERE}/results/summary.json', 'w'), indent=1)
