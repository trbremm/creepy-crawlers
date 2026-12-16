"""Finite sensitivity and conditional phase information. No LLM inference."""

import argparse
import math
import random
from collections import Counter
from pathlib import Path
from statistics import mean

from .fringes import grow, route, stream
from .growth import emit


def sweep():
    results = []
    for mode in ("cycles", "uniform"):
        for n in (96, 192, 384):
            series = []
            for seed in range(201, 213):
                data = stream(seed)
                train, valid, test = data[:n], data[384:512], data[512:]
                changed = train.copy()
                changed[-1] = (*train[-1][:3], 1 - train[-1][-1])

                def fit(rows, threshold):
                    nodes = grow(rows, valid, mode, threshold=threshold)
                    return len(nodes) - 1, [nodes[route(nodes, r)]["column"] for r in test]

                for i in range(16):
                    threshold = i / 50
                    depth, before = fit(train, threshold)
                    altered, after = fit(changed, threshold)
                    series.append(
                        dict(
                            seed=seed,
                            threshold=threshold,
                            depth=depth,
                            depth_change=altered - depth,
                            affected=sum(a != b for a, b in zip(before, after)),
                            correct=sum(a == r[3] for a, r in zip(before, test)),
                        )
                    )
            results.append(dict(mode=mode, n=n, series=series))
    return results


def info(x, y):
    a, b = Counter(x), Counter(y)
    n = len(x)
    return sum(k / n * math.log2(n * k / (a[i] * b[j])) for (i, j), k in Counter(zip(x, y)).items())


def spectrum(seed):
    rng = random.Random(seed)
    phase1, phase2 = rng.random(), rng.random()
    data = []
    for t in range(768):
        a = t / 5
        b = t / 5 + t / 11 + phase1
        c = t / 5 + t / 17 + phase2

        # The common rotation is a nuisance variable.
        def channels(offset):
            def fringe(p, k):
                return math.cos(math.tau * k * ((p + offset) - (a + offset))) > 0.5

            return [fringe(b, 1)] + [fringe(c, k) for k in (1, 2, 3, 4)]

        bits = channels(0)
        if bits != channels(0.371):
            raise ValueError("Common rotation changed relative phase")
        label = int(bits[0] and not bits[2])
        data.append((t, bits, [], label))
    report = {}
    for name in ("global", "inside"):
        rows = [r for r in data[512:] if name == "global" or r[1][0]]
        y = [r[3] for r in rows]
        metrics = []
        for k in (1, 2, 3, 4):
            x = [r[1][k] for r in rows]
            bits = info(x, y)
            null = []
            for _ in range(32):
                rng.shuffle(x)
                null.append(info(x, y))
            metrics.append(dict(k=k, bits=bits, shuffled=mean(null)))
        report[name] = dict(count=len(y), metrics=metrics)
    for name, size in (("fundamental", 2), ("harmonics", 5)):
        rows = [(t, x[:size], z, y) for t, x, z, y in data]
        nodes = grow(rows[:384], rows[384:512], "uniform")
        report[name] = dict(
            gates=[node["gate"] for node in nodes[1:]],
            correct=sum(nodes[route(nodes, r)]["column"] == r[3] for r in rows[512:]),
        )
    return report


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    school = [spectrum(seed) for seed in range(201, 213)]
    emit(out / "harmonics.json", school)
    for s in ("global", "inside"):
        print(
            s,
            [
                (
                    round(mean(row[s]["metrics"][i]["bits"] for row in school), 4),
                    round(mean(row[s]["metrics"][i]["shuffled"] for row in school), 4),
                )
                for i in range(4)
            ],
        )
    print(
        "fundamental / harmonics",
        [sum(d[k]["correct"] for d in school) for k in ("fundamental", "harmonics")],
    )
    result = sweep()
    emit(out / "sweep.json", result)
    for group in result:
        means = []
        for i in range(16):
            rows = [r for r in group["series"] if r["threshold"] == i / 50]
            means.append(
                [
                    i / 50,
                    sum(r["affected"] for r in rows),
                    sum(r["depth"] for r in rows),
                    sum(r["correct"] for r in rows),
                ]
            )
        print(
            group["mode"],
            group["n"],
            "max sensitivity",
            max(means, key=lambda x: x[1]),
            "edges",
            means[0],
            means[-1],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
