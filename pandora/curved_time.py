"""Pandora's isolated Chorus forecast assay. No model or body services."""
import json
from pathlib import Path
import numpy as np
from mendel import curved_time as dna
from volumes import curved_time as tissue
from .chorus import save, same

GOAL = "curved hyper space (with time as coordinate (in this case acting like a cantor diagonal) for navigating chaos (cause and consequence in multi level prediction)"
OP = "pandora/curved_time.py"
SEEDS = (71, 72, 73)
WAITS = (3, 6, 9, 12)


def world(seed, blocks, n):
    rng = np.random.default_rng(seed)
    # Each block has all 16 bins in a different order with common noise.
    # No other state changes with the branch. Whole blocks are held out.
    x = np.concatenate([(rng.permutation(16)+rng.random())/16 for _ in range(blocks)])
    future = []
    y = x
    for _ in range(3):
        y = 1-abs(2*y-1)
        future.append(y > .5)
    outcomes = np.stack(future, axis=1)
    assert np.all(outcomes.reshape(blocks, 16, 3).sum(1) == 8)
    noise = rng.normal(size=(13, blocks, n)).repeat(16, 1)
    return x, noise, outcomes


def measure(board, circuit, case, heads=None, restart=False):
    x, noise, target = case
    levels = circuit[2]
    states = list(tissue.propagate(board, circuit, x, noise))
    if restart:
        saved = np.asarray(json.loads(json.dumps(states[5].tolist())))
        tail = tissue.propagate(board, circuit, x, noise[6:], saved)
        for t, value in enumerate(tail, 6):
            np.testing.assert_array_equal(value, states[t])
    arrivals = []
    for layer in range(4):
        arrivals.append(next((i for i, s in enumerate(states)
                              if np.any(s[:16, levels == layer] != s[0, levels == layer])), None))
    outputs = [states[t][:, levels == 3] for t in WAITS]
    if heads is None:
        return [tissue.fit(o, 2.*target-1) for o in outputs]
    scores = []
    for o, head in zip(outputs, heads, strict=True):
        guessed = tissue.predict(o, head)
        scores.append((guessed == target).sum(0).tolist())
    return dict(arrivals=arrivals, correct=scores, late=float(np.mean(scores[2:])/len(x)))


def one(seed):
    card = dna.write(seed)
    train = world(44370, 32, card["founder"]["points"])
    exam = world(83157, 16, card["founder"]["points"])
    result = {}
    for growth in ("flat", "adaptive"):
        board = dna.grow(card)
        history = tissue.develop(board, growth == "adaptive")
        k = float(tissue.pressure(board))
        arms = {}
        for arm, curvature in (("flat", 0.), ("adaptive", k), ("shuffle", k), ("fixed", 1.)):
            c = tissue.circuit(board, curvature, arm == "shuffle")
            idx, w, level, inlet = c
            heads = measure(board, c, train)
            heads = [tuple(np.array(a.tolist()) for a in pair) for pair in heads]
            row = measure(board, c, exam, heads, restart=True)
            assert row["arrivals"] == [0, 1, 2, 3]
            if arm in ("flat", "adaptive"):
                f, l = tissue.lesions(c)
                row["cut_mass"] = float(abs(w-f).sum())
                row["cut_contacts"] = int(np.count_nonzero(w-f))
                for label, cut in (("forward", f), ("lateral", l),
                                   ("block", w*(level[idx] == level[:, None]))):
                    row[label] = measure(board, (idx, cut, level, inlet), exam, heads)
                assert row["block"]["correct"] == [[128]*3]*4
            arms[arm] = row
        result[growth] = dict(history=history, final_k=k, active=int(np.count_nonzero(w)),
                              arms=arms)
    return dict(card=card, comparison=result)


def grow(request, folder):
    if request != GOAL:
        raise ValueError("Expected the curved time-axis question")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    save(path/"request.json", dict(operation=OP, request=request, hardware=False, hive=False,
                                  waits=WAITS, seeds=SEEDS))
    for seed in SEEDS:
        save(path/f"{seed}.json", one(seed))
    return dict(seeds=SEEDS, training=512, exam=256)


def verify(folder):
    path = Path(folder)
    for seed in SEEDS:
        saved = json.loads((path/f"{seed}.json").read_bytes())
        if not same(saved, one(seed)):
            raise ValueError(f"Different prediction for seed {seed}")
    return dict(reproduced=len(SEEDS))
