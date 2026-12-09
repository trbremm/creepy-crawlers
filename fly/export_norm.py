"""The normalizer cells for the fruit-fly toy (docs/fly/), log 2026-12-09 (normalizer school). Nothing is trained here.
Per seed: shelf norm_e05_avg_s<seed> built as library/density.DenseStrip [F, P, P] at density 1 and 2 (rng 3000 + seed), as sparse link
lists like fly/export_js.py's cells; plus a reference flight with NORM=1 (seed 1, 1x, brake off) to check the JS.
  python fly/export_norm.py    -> docs/fly/fly_norm.js"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import export_js as X
F = X.F

if __name__ == '__main__':
    out = dict(seeds={s: {k: X.cell(f'norm_e05_avg_s{s}', float(k), 1000 + s) for k in ('1', '2')} for s in (1, 2, 3)})
    os.environ['NORM'] = '1'; os.environ['NORM_PART'] = 'norm_e05_avg_s{seed}'
    b = F.make('part', 1, 1.0, 'part', 0); r, tr = F.world(b, 500, 3.0, record=20); out['ref'] = dict(seed=1, m=1, eaten=r['eaten'], tr=tr)
    out['source'] = 'fly/export_norm.py from library/parts/norm_e05_avg_s*.pt'
    path = os.path.join(HERE, '..', 'docs', 'fly', 'fly_norm.js'); open(path, 'w').write('window.FLY_NORM=' + json.dumps(out, separators=(',', ':')) + ';\n')
    print('ref eaten', r['eaten'], 'wrote', path, os.path.getsize(path))
