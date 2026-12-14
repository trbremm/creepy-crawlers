"""Learn which candidate feature to attend to. No access to entities or answers."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).with_name("reference.json")
VOCAB = ("it", "other", "earlier")
SEEDS = (11, 29, 47)


def features(phrase, candidates):
    words = phrase.lower().strip(".").split()
    cue = np.array([w in words for w in VOCAB], dtype=float)
    return np.outer(np.diff(np.asarray(candidates), axis=0)[0], cue).ravel()


def fit(seed):
    # Synthetic candidate contrasts, one varying property per pair.
    x, y = [], []
    for word, direction, axis in [("it", 1, 0), ("other", -1, 0), ("earlier", 1, 1)]:
        pair = [[0, 0], [int(axis == 0), int(axis == 1)]]
        for sign in (-1, 1):
            x.append(features(word, pair[::sign]))
            y.append(int(direction == sign))
    x = np.stack(x)
    w = np.random.default_rng(seed).normal(0, .1, x.shape[1])
    for _ in range(500):
        w -= .5 * x.T @ (1/(1+np.exp(-x @ w))-y) / len(x)
    return w.tolist()


def address(weights, phrase, candidates):
    score = features(phrase, candidates) @ weights
    return None if abs(score) < .5 else int(score > 0)


if __name__ == "__main__":
    models = {str(s): fit(s) for s in SEEDS}
    if not ROOT.exists():
        ROOT.write_text(json.dumps(models, indent=2)+"\n")
    for s, w in json.loads(ROOT.read_text()).items():
        assert np.allclose(models[s], w)
        print(s, np.round(w, 2))
