"""Table of the hilly-meadow effort runs (decide/results/effort/meadow_*.json; log 2026-12-09 effort into fatigue)."""
import os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R = []
for f in sorted(glob.glob(f'{HERE}/results/effort/meadow_*.json')):
    t = open(f).read().strip()
    if t: R.append(json.loads(t.splitlines()[-1]))
keys = sorted(set((r['effort'], r['feed'], r['m']) for r in R))
cols = ['points', 'eaten', 'starved', 'caught', 'exhausted_s', 'fatigue_rmse', 'fatigue_bias', 'v_up', 'v_flat', 'v_down']
lines = ['| effort | counter fed | m | seeds | ' + ' | '.join(cols) + ' |', '|' + '---|' * (4 + len(cols))]
for k in keys:
    q = [r for r in R if (r['effort'], r['feed'], r['m']) == k]
    cell = lambda c: f"{np.mean([r[c] for r in q]):.3f}" if all(r[c] is not None for r in q) else '-'
    rng = lambda c: f"{min(r[c] for r in q):.2f}-{max(r[c] for r in q):.2f}"
    lines.append(f"| {k[0]} | {k[1]} | {k[2]:g} | {len(q)} | " + ' | '.join(cell(c) + (f" ({rng(c)})" if c in ('points', 'fatigue_rmse') else '') for c in cols) + ' |')
out = '\n'.join(lines); print(out); open(f'{HERE}/results/effort/summary.md', 'w').write(out + '\n')
