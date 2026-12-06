"""Crossing behaviour in the sweep world over evolution.  python sweep_eval.py <run name> [worlds 3]
For every saved population (runs/arena/<name>_g<gen>.npz, every 50 generations) in WORLDS fresh sweep worlds (seeds 950000+):
share of the 30 spiders that reach the right side (x > 3.5) alive, share alive at 45 s (after the first wall), share that
cross back (x < -3.5 after having been right), and share alive at 88 s. -> results/arena/islands/sweep_eval_<name>.json"""
import os, sys, json, glob, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arena
name = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 3; out = {}
files = sorted([f for f in glob.glob(f'{HERE}/runs/arena/{name}_g*.npz') if re.fullmatch(re.escape(name) + r'_g\d+\.npz', os.path.basename(f))], key=lambda f: int(re.search(r'_g(\d+)\.npz', f).group(1)))
for f in files:
    g = int(re.search(r'_g(\d+)\.npz', f).group(1)); P = np.load(f)['pop']; rs = []
    for w in range(W):
        st = arena.generation(P, 950_000 + w, 90.0, 'legs', True, 2, scen='sweep', record=True, rec_every=25)
        T = np.array([r['t'] for r in st['rec']]); X = np.array([(r['pos'] @ st['R'])[:, 0] for r in st['rec']])    # canonical x (the arena is rotated per world)
        A = np.array([r['alive'] for r in st['rec']])
        right = (X > 3.5) & A; went = right.any(0); first = np.where(went, right.argmax(0), 10 ** 9)
        back = np.array([((X[first[s]:, s] < -3.5) & A[first[s]:, s]).any() if went[s] else False for s in range(X.shape[1])])
        at = lambda t: A[min(np.searchsorted(T, t), len(T) - 1)].mean() if T[-1] >= t else 0.0
        rs.append(dict(crossed=float(went.mean()), alive45=float(at(45.0)), back=float(back.mean()), alive88=float(at(88.0)),
                       wall=float((st['cause'] == 'wall').mean()), pit=float((st['cause'] == 'pit').mean()), eaten=float((st['cause'] == 'eaten').mean())))
    out[g] = {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}
    print(g, ' '.join(f'{k} {v:.2f}' for k, v in out[g].items()), flush=True)
json.dump(out, open(f'{HERE}/results/arena/islands/sweep_eval_{name}.json', 'w'), indent=1)
