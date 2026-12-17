"""Run python -m playground.highlife.train to rebuild the three readers."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
from pathlib import Path
import subprocess
import numpy as np

HERE = Path(__file__).parent
PATCHES = (np.arange(512)[:, None] >> np.arange(9)) & 1
# Teacher only. The runtime has no access to the labels.
n = PATCHES.sum(axis=1) - PATCHES[:, 4]
Y = 2*np.where(PATCHES[:, 4], (n == 2) | (n == 3), (n == 3) | (n == 6))-1


def fit(x, y):
    """Ridge-preconditioned corrections to examples inside a unit margin."""
    p = np.linalg.solve(x.T @ x + 1e-8*np.eye(x.shape[1]), x.T)
    w = p @ y
    first = int((x @ w * y <= 0).sum())
    for iteration in range(5000):
        margin = x @ w * y
        if margin.min() > .5:
            return w, first, iteration
        w += p @ (y*np.maximum(0, 1-margin))
    raise RuntimeError("Insufficient margin")


def train():
    models, results = {}, {}
    seen, novel = np.split(np.random.default_rng(20261217).permutation(512), [384])
    for seed in (11, 29, 47):
        data = json.loads(subprocess.check_output(["node", HERE/"bench.cjs", "grow", str(seed)]))
        x = np.c_[data["x"], np.ones(512)]
        w, first, iterations = fit(x, Y)
        partial, _, _ = fit(x[seen], Y[seen])
        models[seed] = dict(data["model"], weights=w.tolist())
        results[seed] = dict(ridge_errors=first, corrections=iterations,
                             held_out_errors=int((x[novel] @ partial * Y[novel] <= 0).sum()),
                             max_abs_weight=float(abs(w).max()))
        print(seed, results[seed])
    (HERE/"frozen.js").write_text("globalThis.HighFreeze="+json.dumps(models)+";\n", encoding="utf8")
    (HERE/"training.json").write_text(json.dumps(results, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    train()
