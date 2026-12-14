"""Three independent tag readouts, fitted together on single contrasts."""
import json
from pathlib import Path
import numpy as np
from .check import sentences, BITS, active
from .clause import Scene, PAUSE, STOP, BASE

TRAIN = [BASE, "The light is followed by the beetle.", PAUSE, STOP]
LABELS = np.array([[0,0,0], [1,0,0], [0,1,0], [0,0,1]])


def words(t):
    return set(t.lower().strip(".").split()) - {"the", "beetle", "light", "moth"}


def features(t, vocab):
    return np.array([1.] + [float(w in words(t)) for w in vocab])


def fit(seed):
    vocab = sorted(set.union(*map(words, TRAIN)))
    x = np.stack([features(t, vocab) for t in TRAIN])
    w = np.random.default_rng(seed).normal(0, .1, (x.shape[1], 3))
    for _ in range(500):
        w -= .5 * x.T @ (1/(1+np.exp(-x @ w))-LABELS) / len(x)
    return dict(vocab=vocab, weights=w.tolist())


def load(seed=11):
    path = Path(__file__).with_name(f"tags{seed}.json")
    params = json.loads(path.read_text())
    def detect(line):
        return features(line, params["vocab"]) @ params["weights"] > 0
    return detect


def evaluate(detect):
    report = {}
    for text, a, b, mode, passive in sentences():
        split = "train" if text.rstrip(".") in [t.rstrip(".") for t in TRAIN] else (
            "combined" if passive and mode!="plain" else "new_pair")
        r = report.setdefault(split, dict(forms=0, correct=0, late=0, exact=0, misses=[]))
        expected = [int(passive), int(mode=="guard"), int(mode=="stop")]
        got = detect(text).astype(int).tolist()
        r["forms"] += 1
        r["correct"] += int(got == expected)
        if got != expected and [expected, got] not in r["misses"]:
            r["misses"].append([expected, got])
        for initial in BITS:
            s = Scene(detector=detect)
            s.tick(text, initial)
            for h in BITS:
                out = s.tick("", h)
                r["late"] += 1
                r["exact"] += int((out["actor"], out["target"], out["guard"], out["stopped"],
                                   out["thenActive"], out["active"]) ==
                                  (a, b, *expected[1:], active(mode, initial, a), active(mode, h, a)))
    return report


if __name__ == "__main__":
    results = {}
    for seed in (11,29,47):
        path = Path(__file__).with_name(f"tags{seed}.json")
        params = fit(seed)
        if path.exists():
            assert np.allclose(params["weights"], json.loads(path.read_text())["weights"])
        else:
            path.write_text(json.dumps(params, indent=2))
        results[seed] = evaluate(load(seed))
    print(json.dumps(results, indent=2))
