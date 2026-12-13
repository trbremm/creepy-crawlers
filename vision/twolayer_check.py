"""Rung 5e check: does the D layer of the two-layer medulla carry a delayed copy of the lamina? corr(D_i(t), L_i(t-k)) for k = 0..3,
and the best linear fit of D from the lamina's last 4 ticks at the same and neighbouring columns (R^2). figure_probe 'oppose' worlds, 2x.
  python -B vision/twolayer_check.py -> results/gmed2_check.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import twolayer as TL, figure_probe as FP, eye as E, stack as SK
res = {}
for seed, ls, suf in ((1, 1, ''), (5, 2, ''), (6, 3, ''), (1, 1, '_cold'), (5, 2, '_cold'), (6, 3, '_cold')):
    pl, pd, pc = E.load(f'glam_bp_s{ls}', ls), E.load(f'gmed2_d_s{seed}{suf}', 1), E.load(f'gmed2_c_s{seed}{suf}', 1)
    rng = np.random.default_rng(2079); S = SK.Stack([pl, pd, pc], 12, 2.0, rng, [False, True, True], jitter=True)
    FP.EYE = lambda n, em, r: (S, 0); _, X, _ = FP.world(64, 120, rng, 'oppose', 2.0); FP.EYE = None
    with torch.no_grad(): O = S.run(torch.tensor(X)[..., None]).numpy()[:, 10:]
    L, D = O[:, :, 0], O[:, :, 1]
    c = {k: round(float(np.corrcoef(D[:, k:].ravel(), L[:, :L.shape[1] - k].ravel())[0, 1]), 3) for k in range(4)}
    feats = [np.roll(L, j, 2)[:, 3 - k:L.shape[1] - k] for k in range(4) for j in (-1, 0, 1)]
    A = np.stack([f.ravel() for f in feats] + [np.ones(feats[0].size)], 1); y = D[:, 3:].ravel(); w, *_ = np.linalg.lstsq(A, y, rcond=None)
    r2 = 1 - ((A @ w - y) ** 2).mean() / y.var(); res[f's{seed}{suf}'] = dict(corr_lag=c, r2_from_lamina=round(float(r2), 3)); print(seed, suf, res[f's{seed}{suf}'], flush=True)
json.dump(res, open(f'{HERE}/results/gmed2_check.json', 'w'), indent=1)
