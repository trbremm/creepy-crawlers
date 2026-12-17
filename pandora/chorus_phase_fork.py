"""Fresh phase ranking with exchanged contact feedback."""
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np

from pandora.chorus_phase import RESULT, paired, replay, setup


def trial(job):
    seed, port = job
    recipe = setup(seed, port)
    fit = replay(recipe, port, 13, False)
    test, exchanged = replay(recipe, port, 14, False, fork=True)
    scores = {}
    for key, x in [("sites", test), ("exchanged", exchanged), ("mean", test)]:
        def features(a):
            f = np.abs(a[:, :, 2:])
            return f.mean(-1, keepdims=True) if key == "mean" else f
        axis = paired(features(fit)).mean(0)
        votes = (paired(features(x)) * axis).sum(-1)
        scores[key] = (.5 + .5*np.sign(votes).mean(0)).tolist()
    return dict(seed=seed, fast_port=port, scores=scores)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(trial, [(s, p) for s in (124, 125, 126) for p in range(2)]))
    RESULT.with_name("phase_fork.json").write_text(
        json.dumps(rows, indent=2, allow_nan=False)+"\n", encoding="utf8")
    for key in rows[0]["scores"]:
        a = np.array([r["scores"][key] for r in rows])
        print(key, a.mean(), a.mean(0), a.mean(1))
