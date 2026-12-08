"""Trained sphere/flat volumes, no retraining: held answer after many more settle steps. Is the failure at bigger radii only a matter of time?"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ['STEPS'] = '0'
out = []
for geo in ('sphere', 'flat'):
    os.environ['GEO'] = geo
    if 'spherevol' in sys.modules: del sys.modules['spherevol']
    import spherevol as V
    for s in (1, 2, 3):
        net = V.Vol(s); net.load_state_dict(torch.load(f'{HERE}/runs/sphere_{geo}_s{s}.pt')['state'])
        for R in (2.0, 3.0, 4.0, 6.0):
            sh = V.Shape(R); rng = np.random.default_rng(7); src = torch.tensor(rng.integers(0, sh.n, 40)); S = V.settle(R); steps = [S, 2 * S, 3 * S, 4 * S]
            with torch.no_grad(): ls = net.run(sh, src, steps)
            r = [V.score(sh, src, l) for l in ls]; ok = [float(x[2].double().mean()) for x in r]; hit = [float(x[0].double().mean()) for x in r]
            print(f'{geo} s{s} R{R}: held ok after 1x/2x/3x/4x settle ({S} steps each x): ' + ' '.join(f'{v:.2f}' for v in ok) + ' | hit ' + ' '.join(f'{v:.2f}' for v in hit), flush=True)
            out.append(dict(geo=geo, seed=s, R=R, steps=steps, ok=ok, hit=hit))
json.dump(out, open(f'{HERE}/results/sphere_longer_settling.json', 'w'), indent=1)
