"""Control: HAND-SET adapting points on the frozen startle part (no school), to see what neuron fatigue can do at all when it is strong.
  python neurons/habit_adapt_hand.py  -> neurons/results/habit_adapt_hand.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plastic as PL, habit_school as HS
out = {}
for base in ('startle_s1', 'startle_s2', 'startle_s3'):
    p = HS.load_base(base)
    for eta, g in ((0.05, 2.0), (0.1, 4.0), (0.2, 8.0)):
        ad = PL.Adapt(eta=eta, lam=0.02, g=g); k = f'{base}_eta{eta}_g{g}'
        out[k] = {f'N16_m{m:g}': HS.probe(p, None, ad, 16, m, 4258) for m in (0.5, 1.0, 2.0)}
        print(k, out[k]['N16_m1'], flush=True)
json.dump(out, open(f'{HERE}/results/habit_adapt_hand.json', 'w'), indent=1)
