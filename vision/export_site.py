"""Recorded runs of the trained eye parts for the site page docs/vision/ (played back in the page; nothing runs in JS).
  python export_site.py      -> docs/vision/runs.json
bearing: v3 mirror-paired eye, seed 1, eyes of 12 and 24 units, 240 ticks of drifting scenes (new scene every 40 ticks);
motion: v2 (high-pass input), seed 1, eye of 12 units, 240 ticks of a turning texture."""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['SETTLE'] = '6'
import eye as E, bearing as BR, motion as MO

r3 = lambda a: np.round(np.asarray(a, dtype=float), 3).tolist()
out = dict(bearing=[], motion=[])
with torch.no_grad():
    for N in (12, 24):
        x, y, th, s, _, nb = BR.scenes(1, 240, N, np.random.default_rng(7), hold=(40, 41), nprob=(0.1, 0.4, 0.4, 0.1))
        o = E.run(E.load('bearing_s1_mir', 1), x, mirror=1); a = E.arrow(o)[0]; raw = E.arrow(x - x.mean(-1, keepdim=True))[0]
        out['bearing'].append(dict(N=N, b=r3(x[0]), o=r3(o[0]), arrow=r3(a), raw=r3(raw), target=r3(th[0]), strength=r3(s[0]), nblob=nb[0].tolist()))
    os.environ['DERIV'] = '1'; E.DERIV = 1
    x, v, _ = MO.scenes(1, 240, 12, np.random.default_rng(3), 'mixed', hold=(240, 241))
    o = E.run(E.load('motion_s1_d', 1, 2), x, mirror=0)
    out['motion'].append(dict(N=12, b=r3(x[0]), o=r3(o[0]), mean=r3(o[0].mean(-1)), v=r3(v[0])))
fn = os.path.join(HERE, '..', 'docs', 'vision', 'runs.json'); os.makedirs(os.path.dirname(fn), exist_ok=True)
json.dump(out, open(fn, 'w'), separators=(',', ':')); print(fn, os.path.getsize(fn), 'bytes')
