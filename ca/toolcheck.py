"""Is the counter tool's failure on mixed-scene training an optimisation problem or a real limit?
For each counter tool (seeds 6, 16, 26): fit only its read-out (wo, bo) on mixed scenes for 600 / 3000 / 10000 steps,
and on soups for 600 steps (reference). Also: the best read-out for both (fit on soups) scored on mixed scenes.
Run from this folder:  DEV=cuda python toolcheck.py  -> results/toolcheck.json"""
import json, os
import numpy as np, torch, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(1)
OUT = {}
for seed in (6, 16, 26):
    CT = {k: v for k, v in torch.load(f'runs/sp_counter_{seed}.pt').items() if not k.startswith('head')}
    v = S.build(CT)
    for p in v.parameters(): p.requires_grad_(False)
    v.wo.requires_grad_(True); v.bo.requires_grad_(True)
    for data, checks in [('mixed', (600, 3000, 10000)), ('soup', (600,))]:
        with torch.no_grad(): v.wo.zero_(); v.bo.zero_()
        opt = torch.optim.Adam([v.wo, v.bo], 3e-3); rng = np.random.default_rng(0)
        for it in range(1, max(checks) + 1):
            X, Y = S.data(data, 64, rng)
            loss = Fn.binary_cross_entropy_with_logits(v(S.tt(X)), S.tt(Y)); opt.zero_grad(); loss.backward(); opt.step()
            if it in checks:
                s = S.score(v, 'act'); OUT[f'counter{seed} readout@{data} {it} steps'] = s
                print(f'counter {seed} read-out fit on {data:5s} {it:5d} steps | ' + ' '.join(f'{k} {x:6.2f}' for k, x in s.items()), flush=True)
os.makedirs('results', exist_ok=True)
path = 'results/toolcheck.json'; n = 1
while os.path.exists(path): path = f'results/toolcheck_{n}.json'; n += 1
json.dump(OUT, open(path, 'w')); print('wrote', path)
