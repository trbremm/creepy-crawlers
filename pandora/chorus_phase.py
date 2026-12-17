"""Paired phase probes on a live Chorus boundary. OPENBLAS_NUM_THREADS=1."""
from concurrent.futures import ProcessPoolExecutor
import json

import numpy as np

from pandora.chorus_irregular import OUT, setup, train
from volumes.chorus_return import Boundary

RESULT = OUT.with_name("phase.json")
END = 160
DELAYS = np.array([-52, -44, 12, 20, 28, 36])
N = 96


def schedules(signs, single):
    times = np.arange(16, END+1, 16)
    pair = np.zeros((2, END+49))
    for row, shift in zip(pair, (-4, 4)):
        moved = times.copy()
        moved[7 if single else 0:8] += shift
        row[moved] = signs
    return pair


def replay(recipe, port, draw, single, count=N, fork=False):
    b = recipe[0]
    rng = np.random.default_rng([b["card"]["seed"], 608, draw])
    states = np.empty((count, 2, len(DELAYS), len(b["readout"])))
    if fork:
        exchanged = np.empty_like(states)
    for i in range(count):
        pair = schedules(rng.choice([-4., 4.], 10), single)
        fast = rng.choice([-1., 1.], pair.shape[1])
        eps = rng.standard_normal((len(fast), len(b["idx"]))) * b["card"]["noise"]
        branches = []
        for j, pulses in enumerate(pair):
            cell = Boundary(*recipe)
            samples = np.stack((fast, pulses))[[port, 1-port]].T
            start = 0
            for k, end in enumerate(END + DELAYS):
                for t in range(start, end+1):
                    cell.step(samples[t], eps[t])
                    if fork and t == END:
                        branches.append(cell.checkpoint())
                states[i, j, k] = cell.x[b["readout"]]
                start = end+1
        if fork:
            exchanged[i, :, :2] = states[i, :, :2]
            for j in range(2):
                cell = Boundary(*recipe)
                cell.restore(dict(branches[1-j], x=branches[j]["x"]))
                # Both pulse streams are zero here. Fast signs and noise coincide.
                start = END+1
                for k, end in enumerate(END + DELAYS[2:], 2):
                    for t in range(start, end+1):
                        cell.step(samples[t], eps[t])
                    exchanged[i, j, k] = cell.x[b["readout"]]
                    start = end+1
    return (states, exchanged) if fork else states


def probes(x, board, beta):
    sites = np.abs(x)
    left = board["xyz"][board["readout"], 0] < .5
    return dict(sites=sites, left=sites[..., left], right=sites[..., ~left],
                mean=sites.mean(-1, keepdims=True),
                reader=np.abs(x @ beta[:-1, -2:-1] + beta[-1, -2]))


def paired(x):
    return x[:, 0] - x[:, 1]


def score(fit, test, single):
    # Unit vector pointing from off-beat to on-beat, learned only under drive.
    delta = paired(fit).mean(0)
    axis = delta[0] - delta[1]
    axis /= max(np.linalg.norm(axis), 1e-12)
    out = {}
    for key, x in [("train_shift", test), ("one_shift", single)]:
        out[key] = (paired(x).mean(0) @ axis).tolist()
    # Which member came from the earlier train? Separate axis per delay.
    # Exact ties receive half credit. This is a paired ranking, not a classifier.
    votes = (paired(test) * delta).sum(-1)
    out["rank"] = (.5 + .5*np.sign(votes).mean(0)).tolist()
    return out


def trial(job):
    seed, port = job
    recipe = setup(seed, port)
    beta = train(recipe, port)[1]
    groups = [probes(replay(recipe, port, draw, single), recipe[0], beta)
              for draw, single in [(11, False), (12, False), (12, True)]]
    scores = {name: score(*(g[name] for g in groups)) for name in groups[0]}
    return dict(seed=seed, fast_port=port, scores=scores)


def report(rows):
    for name in rows[0]["scores"]:
        print(name)
        for key in ("train_shift", "one_shift", "rank"):
            a = np.array([r["scores"][name][key] for r in rows])
            print(key, a.mean(0).round(6), "positive", (a > (.5 if key == "rank" else 0)).sum(0))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(trial, [(s, p) for s in (121, 122, 123) for p in range(2)]))
    RESULT.write_text(json.dumps(rows, indent=2, allow_nan=False)+"\n", encoding="utf8")
    report(rows)
