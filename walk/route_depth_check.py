"""REVIEW 2026-12-06 10:50, items 1 and 2: (a) is it depth that carries reach in the route volume? The trained volume (routevol_<s>_short)
with the messages between layers silenced at test time, against itself, the flat sheet (route_<s>_short) and the hand rule;
(b) the same with the 'been here' trace on the walker. Fresh test mazes (seed 2024, not used before).   -> results/route_depth_check.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import routeschool as R, routevol as V, route_walk as RW
out = {}
for n, B, Ks in ((16, 60, (10, 24)), (32, 30, (20, 24))):
    rng = np.random.default_rng(2024 + n); L, g, ok, d = R.batch(rng, n, B)
    for K in Ks:
        with torch.no_grad(): lgh = R.hand(L, g, K)
        h = R.score(lgh, L, ok, d, np.random.default_rng(1)); ht = RW.walks(lgh, L, d, 1.0, np.random.default_rng(1)); out[f'n{n}_K{K}_hand'] = dict(plain=h, trace=ht)
        print(f"{n} x {n} K {K:2d} hand            cells right {h['right']:.1%}  gets there {h['gets_there']:.0%}  | with trace {ht['gets_there']:.0%}, stretch {ht['stretch']:.2f}", flush=True)
        for s in (1, 2, 3):
            vol = V.Volume().to(R.DEV); vol.load_state_dict(torch.load(f'{HERE}/runs/routevol_{s}_short.pt', map_location=R.DEV)['state'])
            flat = R.Sheet().to(R.DEV); flat.load_state_dict(torch.load(f'{HERE}/runs/route_{s}_short.pt', map_location=R.DEV)['state'])
            with torch.no_grad(): lgs = dict(volume=vol(L, g, K), volume_cut=vol(L, g, K, cut=True), flat=flat(L, g, K))
            for name, lg in lgs.items():
                a = R.score(lg, L, ok, d, np.random.default_rng(1)); t = RW.walks(lg, L, d, 1.0, np.random.default_rng(1)); out[f'n{n}_K{K}_{name}_{s}'] = dict(plain=a, trace=t)
                print(f"{n} x {n} K {K:2d} {name:10s} seed {s} cells right {a['right']:.1%}  gets there {a['gets_there']:.0%}  | with trace {t['gets_there']:.0%}, stretch {t['stretch']:.2f}", flush=True)
json.dump(out, open(f'{HERE}/results/route_depth_check.json', 'w'), indent=1)
