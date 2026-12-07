"""Meeting-point volumes, no retraining: how close is the 'on' set to the halfway circle? Recall, precision, and precision with 2x tolerance
(an on point counts if its distances to the two spots differ by < 0.7 instead of 0.35, as the opposite-point task's 'clean' allowed 2x)."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ['STEPS'] = '0'; os.environ['TASK'] = 'meet'
out = []
for geo in ('sphere', 'flat'):
    os.environ['GEO'] = geo
    if 'spherevol' in sys.modules: del sys.modules['spherevol']
    import spherevol as V
    for s in (1, 2, 3):
        p = f'{HERE}/runs/sphere_{geo}_s{s}_meet.pt'
        if not os.path.exists(p): continue
        net = V.Vol(s); net.load_state_dict(torch.load(p)['state'])
        for R in (2.0, 2.5):
            sh = V.Shape(R); rng = np.random.default_rng(5); src = V.draw(sh, 60, rng); S = V.settle(R)
            with torch.no_grad(): l, = net.run(sh, src, [S])
            gap = (sh.D[src[:, 0]] - sh.D[src[:, 1]]).abs(); on = l > 0; y = gap < V.BAND
            rec = ((on & y).sum(1) / y.sum(1)).mean().item(); pre = ((on & y).sum(1) / on.sum(1).clamp(min=1)).mean().item()
            pre2 = ((on & (gap < 2 * V.BAND)).sum(1) / on.sum(1).clamp(min=1)).mean().item(); size = (on.sum(1).double() / y.sum(1)).mean().item()
            ok2 = (((on & y).sum(1) / y.sum(1) >= 0.8) & ((on & (gap < 2 * V.BAND)).sum(1) / on.sum(1).clamp(min=1) >= 0.8)).double().mean().item()
            print(f'{geo} s{s} R{R}: recall {rec:.2f} precision {pre:.2f} precision(2x tol) {pre2:.2f} on-set size / circle size {size:.1f} | ok with 2x tol {ok2:.2f}', flush=True)
            out.append(dict(geo=geo, seed=s, R=R, recall=rec, precision=pre, precision_2x=pre2, size_ratio=size, ok_2x=ok2))
json.dump(out, open(f'{HERE}/results/sphere_meet_detail.json', 'w'), indent=1)
