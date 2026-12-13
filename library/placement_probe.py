"""Does a field part below 1x behave like its sample (the place its points land) rather than its field? (log 2026-12-13 10:35, PR 289)
For each part: its own job test (library/avg_eval.py) on NCL jitter-free clouds (only where the points land changes) at each density,
with point-evaluated links (plain CloudStrip, sigma 0) and with arc links (legwhy.GroupStrip: each point stands for its arc).
  python library/placement_probe.py <part> ...   (MS default 0.5,1; CLOUDS default 8) -> library/results/legwhy/placement_<part>.json"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, fieldpart as FP, legwhy as L, avg_eval as AE
NCL = int(os.environ.get('CLOUDS', '8')); MS = [float(v) for v in os.environ.get('MS', '0.5,1').split(',')]
for name in sys.argv[1:]:
    res = {}
    for arm in ('plain', 'quad'):
        for m in MS:
            sc = []
            for c in range(NCL):
                rng = np.random.default_rng(2000 + c)
                PT.Strip = (lambda slots, loop=False: FP.CloudStrip(slots, m, rng, sigma=0.0, loop=loop)) if arm == 'plain' else \
                           (lambda slots, loop=False: L.GroupStrip(slots, m, rng, loop=loop))
                sc.append(AE.test(name)); PT.Strip = AE._Plain
            res[f'{arm}@{m:g}'] = sc; k = list(sc[0])
            print(name, f'{arm:5s} {m:g}x', '  '.join(f'{kk}: mean {np.mean([s[kk] for s in sc]):.3f} range {min(s[kk] for s in sc):.3f}-{max(s[kk] for s in sc):.3f}' for kk in k), flush=True)
    os.makedirs(f'{HERE}/results/legwhy', exist_ok=True); json.dump(res, open(f'{HERE}/results/legwhy/placement_{name}.json', 'w'), indent=1)
