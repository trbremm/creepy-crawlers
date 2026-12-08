"""Summary of spider/results/keep_eval_*.json: per part and density, webs whose spiral reaches the hub (>= 4 laps), spacing, crossings.
A good web: >= 4 laps, no crossing, every spacing between glue points on a radius >= 0.2 m (half the asked 0.45)."""
import json, glob, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); out = []
for fn in sorted(glob.glob(f'{HERE}/results/keep_eval_*.json')):
    rows = json.load(open(fn)); keys = sorted({(r['part'], r['m']) for r in rows})
    for k in keys:
        R = [r for r in rows if (r['part'], r['m']) == k]; full = [r for r in R if r.get('laps', 0) >= 4]
        good = [r for r in full if r.get('crossings', 9) == 0 and r.get('spacing_min', -1) >= 0.2]
        sm = [r['spacing_mean'] for r in full]; cv = [r['spacing_cv'] for r in full]
        line = dict(part=k[0], m=k[1], webs=len(R), full=len(full), good=len(good), spacing=[round(min(sm), 3), round(max(sm), 3)] if sm else None,
                    cv=[round(min(cv), 3), round(max(cv), 3)] if cv else None, crossings=sum(r.get('crossings', 0) for r in full))
        out.append(line); print(json.dumps(line))
json.dump(out, open(f'{HERE}/results/keep_summary.json', 'w'), indent=1)
