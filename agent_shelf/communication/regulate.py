"""One-block-delayed threshold selection on the existing finite fringe router."""

import argparse
import random
from pathlib import Path
from statistics import mean

from .fringes import grow, route, stream
from .growth import emit

GRID = tuple(i / 50 for i in range(16))


def paths(training, validation, mode):
    # Threshold only truncates the chain. Earlier decisions do not depend on later nodes.
    chain = grow(training, validation, mode, threshold=0)
    gains = [max(c["gain"] for c in node["candidates"]) for node in chain[:-1]]
    for t in GRID:
        depth = next((i for i, g in enumerate(gains) if g <= t), len(gains))
        yield chain[: depth + 1]


def block(seed, noise, mode):
    rows = stream(seed)
    if noise:
        rng = random.Random(seed + 81000)
        rows = [(*r[:3], rng.randrange(2)) for r in rows]
    train, validation, calibration, exam = rows[:192], rows[192:288], rows[288:512], rows[512:]
    perturbed = train[:-1] + [(*train[-1][:3], 1 - train[-1][-1])]
    profiles = []
    cache = {}
    for chain, other in zip(paths(train, validation, mode), paths(perturbed, validation, mode)):

        def predictions(nodes):
            key = tuple((n["gate"], n["column"]) for n in nodes)
            if key not in cache:
                cache[key] = [nodes[route(nodes, r)]["column"] for r in calibration + exam]
            return cache[key]

        guess = predictions(chain)
        alternative = predictions(other)
        profiles.append(
            dict(
                depth=len(chain) - 1,
                calibration=sum(v == r[-1] for v, r in zip(guess, calibration)),
                correct=sum(v == r[-1] for v, r in zip(guess[len(calibration) :], exam)),
                affected=sum(
                    a != b
                    for a, b in zip(guess[len(calibration) :], alternative[len(calibration) :])
                ),
            )
        )
    return profiles


def choose(scores, current):
    return min(
        range(len(GRID)),
        key=lambda i: (-scores[i]["calibration"], scores[i]["depth"], abs(i - current), i),
    )


def delayed(blocks, initial):
    selected = []
    current = initial
    for b in blocks:
        selected.append(current)
        current = choose(b, current)
    return selected


def experiment(mode):
    dev = [block(3000 + i, i % 2, mode) for i in range(24)]
    totals = [
        dict(
            calibration=sum(b[i]["calibration"] for b in dev), depth=sum(b[i]["depth"] for b in dev)
        )
        for i in range(len(GRID))
    ]
    initial = choose(totals, 1)
    runs = []
    for seed in range(12):
        for direction in range(2):
            noise = [bool(direction ^ (i // 6 == 1)) for i in range(18)]
            start = 5000 + 100 * seed + 30 * direction
            blocks = [block(start + i, n, mode) for i, n in enumerate(noise)]
            adaptive = delayed(blocks, initial)
            sham = adaptive.copy()
            random.Random(start + 20000).shuffle(sham)
            schedules = dict(
                adaptive=adaptive,
                shuffled=sham,
                fixed=[initial] * 18,
                original=[1] * 18,
                zero=[0] * 18,
            )
            for i, b in enumerate(blocks):
                runs.append(
                    dict(
                        seed=seed,
                        direction=direction,
                        block=i,
                        noise=noise[i],
                        source=start + i,
                        choices={
                            k: dict(b[v[i]], threshold=GRID[v[i]]) for k, v in schedules.items()
                        },
                    )
                )
    summary = {}
    for label in schedules:

        def avg(key, noise=None):
            return mean(
                r["choices"][label][key] for r in runs if noise is None or r["noise"] == noise
            )

        summary[label] = dict(
            accuracy=avg("correct") / 256,
            structured=avg("correct", False) / 256,
            random=avg("correct", True) / 256,
            random_branches=avg("depth", True),
            structured_branches=avg("depth", False),
            flip_rate=avg("affected") / 256,
            threshold=avg("threshold"),
        )
    pairs = {}
    for control in ("fixed", "shuffled", "zero"):
        differences = [
            sum(
                r["choices"]["adaptive"]["correct"] - r["choices"][control]["correct"]
                for r in runs
                if r["seed"] == seed
            )
            for seed in range(12)
        ]
        pairs[control] = differences
    print(mode, GRID[initial], summary, pairs)
    return dict(mode=mode, initial=GRID[initial], summary=summary, paired=pairs, runs=runs)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    out = p.parse_args().out
    out.mkdir(parents=True, exist_ok=False)
    for mode in ("cycles", "uniform"):
        emit(out / (mode + ".json"), experiment(mode))
