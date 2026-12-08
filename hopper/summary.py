"""Summary of pond evaluations: python hopper/summary.py hopper/results/pond_eval*.json"""
import sys, json, numpy as np
rows = []
for fn in sys.argv[1:]: rows += json.load(open(fn))['rows']
keys = sorted({(r['arm'], r['k'] if r['arm'] == 'parts' else 0, r['m']) for r in rows}, key=lambda x: (x[0], x[1], x[2]))
print(f"{'arm':8s} {'k':>2s} {'m':>4s} {'n':>3s} {'leaves/90s':>10s} {'sd':>5s} {'jumps':>6s} {'splash/jump':>11s} {'|range err| med':>15s} {'p90':>5s}")
out = []
for a, k, m in keys:
    R = [r for r in rows if r['arm'] == a and (r['k'] if a == 'parts' else 0) == k and r['m'] == m]
    e = [r['eaten'] for r in R]; j = sum(r['jumps'] for r in R); sp = sum(sum(1 for ev in r.get('events', []) if ev[0] == 'jump_splash') for r in R)
    re = np.abs(np.concatenate([np.array(r.get('range_err', []), float) for r in R])) if a in ('parts',) else np.array([])
    line = dict(arm=a, k=k, m=m, n=len(R), eaten=round(float(np.mean(e)), 2), sd=round(float(np.std(e)), 2), jumps=j, splash_per_jump=round(sp / max(j, 1), 3),
                range_med=round(float(np.median(re)), 2) if len(re) else None, range_p90=round(float(np.percentile(re, 90)), 2) if len(re) else None, n_jumps_ranged=len(re))
    out.append(line); print(f"{a:8s} {k:2d} {m:4g} {len(R):3d} {line['eaten']:10.2f} {line['sd']:5.2f} {j:6d} {line['splash_per_jump']:11.3f} {str(line['range_med']):>15s} {str(line['range_p90']):>5s}")
if len(sys.argv) > 1: json.dump(out, open(sys.argv[1].rsplit('/', 1)[0] + '/pond_summary.json', 'w'), indent=1)
