"""Press depths that tentskin_drum.skin_fields draws for skin 1 on the 300 board touches (16 segments), per spacing. The rng also feeds
the skin's noise, so the depths differ by spacing. For feeldrum.mjs.  python tentacle_toy/feel_ref/drum_depths.py [OUT_DIR]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); WALK = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path.insert(0, WALK)
import numpy as np
import tentfeel  # noqa: F401  (before tentacle: it sets the muscle env that tentacle reads on import)
import tentskin as K, tentcomb as C, tentacle as tt
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/drumref'
n = 16; ps = C.touches(n, 300, 77_700 + n); sl = tt.LENGTH / n; res = {}
for S in (0.0125, 0.025, 0.05):
    rng = np.random.default_rng(1 + 900); dep = []
    for p in ps: dep.append(rng.uniform(0.004, 0.025)); K.episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], dep[-1], rng)
    res[str(S)] = dep
json.dump(res, open(f'{OUT}/drum_depths16.json', 'w')); print('depths written', {k: round(float(np.mean(v)), 4) for k, v in res.items()})
