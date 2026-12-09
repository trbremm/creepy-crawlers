"""Calibration gains for the fruit-fly toy (docs/fly/), log 2026-12-09 (calibration without retraining). Nothing is trained here.
Per seed: the bearing eye's gain (EYECAL: one scalar so its mean arrow on 72 static fruit scenes is a unit arrow) and each exported adder
cloud's read-out gain (library/calib.probe: match the part's own exact-1x arrows on random held inputs), for the same clouds as
fly/export_js.py (DenseStrip at density 1 and 2, rng 1000 + seed). Plus a reference flight with both calibrations, to check the JS.
  python fly/export_calib.py    -> docs/fly/fly_calib.js"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['EYECAL'] = '1'
import fly as F, calib as CB


def adder_gain(seed, m):
    p = F.lib.load(f'sum_avg_s{seed}'); slots = [None, p, None]; st = F.DN.DenseStrip(slots, m, True, np.random.default_rng(1000 + seed))
    return round(CB.probe(st, slots, 'o'), 4)


if __name__ == '__main__':
    out = dict(seeds={s: dict(eye=round(F.Eye(s).gain, 4), adder={'1': adder_gain(s, 1.0), '2': adder_gain(s, 2.0)}) for s in (1, 2, 3)})
    os.environ['CALIB'] = 'avg+probe'
    b = F.make('part', 1, 1.0, 'part', 0); r, tr = F.world(b, 500, 3.0, record=20); out['ref'] = dict(seed=1, m=1, eaten=r['eaten'], tr=tr)
    out['source'] = 'fly/export_calib.py (EYECAL=1, CALIB=avg+probe)'
    path = os.path.join(HERE, '..', 'docs', 'fly', 'fly_calib.js'); open(path, 'w').write('window.FLY_CALIB=' + json.dumps(out, separators=(',', ':')) + ';\n')
    print(json.dumps(out['seeds']), 'ref eaten', r['eaten'], 'wrote', path)
