"""Rung 5c check: is the blur in the frozen lamina? The hand two-neighbour Reichardt detector (oppose.hand_emd) run on the raw image vs on
the lamina glam_s2's per-column read-outs, scored by direction under a one-column figure moving against the bg (figure_probe 'oppose').
  python -B vision/lamina_blur.py -> results/lamina_blur.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import figure_probe as FP, oppose as O, eye as E, stack as SK
res = {}
for em in (1.0, 2.0, 3.0):
    rng = np.random.default_rng(2077 + int(em)); M, X, P = FP.world(96, 140, rng, 'oppose', em); vfig = FP.LAST['vfig']
    S = SK.Stack([E.load('glam_s2', 2)], FP.N, em, np.random.default_rng(5), [False], jitter=True); st = S.init(96); L = []
    for t in range(X.shape[1]):
        o, st = S.step(torch.tensor(X[:, t])[..., None], st); L.append(o[:, 0].numpy())
    L = np.stack(L, 1); P2 = P[:, 20:]
    r = {nm: round(O.sign_acc(O.lp(O.hand_emd(Z)[:, 20:], 2), P2, vfig), 3) for nm, Z in (('image', X), ('lamina', L), ('lamina_neg', -L))}
    # how wide is the lamina's response to one bright column? (spatial spread of its read-out)
    res[f'm{em:g}'] = r; print(em, r, flush=True)
json.dump(res, open(f'{HERE}/results/lamina_blur.json', 'w'), indent=1)
