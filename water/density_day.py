"""Food per minute in the pond at other point densities (the 12-08 rule: test every new part at ½x, 2x, 3x with jitter).
The averaged parts (wave chain, cord, fin cells) run at density m with links divided by m (library/density.py DenseStrip, jitter 0.05);
the clock ring (old summed part) and the eye (vision module) stay at 1x.
  CREATURE=fish MUSCLES=hand,fin_es_s1 MS=0.5,1,2,3 WORLDS=5 python water/density_day.py  -> water/results/density_<creature>[TAG].json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import fish as F, octopus as O
torch.set_num_threads(1)
CR = os.environ.get('CREATURE', 'fish'); MUS = os.environ.get('MUSCLES', 'hand').split(','); MS = [float(v) for v in os.environ.get('MS', '0.5,1,2,3').split(',')]
WORLDS = int(os.environ.get('WORLDS', '5')); MIXES = [int(v) for v in os.environ.get('MIXES', '1,2,3').split(',')]; TAG = os.environ.get('TAG', '')
res = []; t0 = time.time()
for mus in MUS:
    for m in MS:
        for i in MIXES:
            for w in range(WORLDS):
                rng = np.random.default_rng(100 * i + w + int(10 * m))
                br = F.FishBrain(F.spec(i, mus), m=m, rng=rng) if CR == 'fish' else O.OctoBrain(F.spec(i, mus), m=m, rng=rng)
                o = F.day(br, int(os.environ.get('WORLD0', '2000')) + w, None if CR == 'fish' else O.body()); res.append(dict(muscle=mus, m=m, mix=i, world=w, **o))
        e = [r['eaten'] for r in res if r['muscle'] == mus and r['m'] == m]
        print(f'{CR} {mus:12s} m {m:4.2f}: food/min {np.mean(e):5.1f} (sd {np.std(e):4.1f}, n {len(e)})  [{time.time() - t0:.0f}s]', flush=True)
json.dump(res, open(f'{HERE}/results/density_{CR}{TAG}.json', 'w'), indent=1)
