"""Measure opposed sockets and alternative collectors on matched streaming inputs."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np

from comparison_school import fixtures

SEEDS = (11, 29, 47)
LANES = (4, 8, 16, 24)
LEAK = 0.5
REACH = 0.9
THRESHOLD = 0.0015
TICKS = 24
ARMS = {
    "ring": ("chevron", "ring"),
    "open": ("chevron", "open"),
    "direct": ("chevron", "direct"),
    "separated": ("separated", "ring"),
    "parallel": ("parallel", "ring"),
}


def geometry(lanes, jitter, embedding):
    widths = {
        "chevron": [1.55, 0.95, 0.35],
        "separated": [2.05, 1.45, 0.85],
        "parallel": [0.35, 0.35, 0.35],
    }
    one_side = np.stack(np.broadcast_arrays(
        np.array(widths[embedding])[:, None], np.arange(3)[:, None], np.arange(lanes)
    ), axis=-1) + jitter
    return np.stack((one_side, one_side * [-1, 1, 1]), axis=1)


def facing_sockets(points):
    delta = points[-1, 0, :, None] - points[-1, 1, None, :]
    contacts = np.linalg.norm(delta, axis=-1) <= REACH
    assert np.all(contacts.sum(axis=0) <= 1) and np.all(contacts.sum(axis=1) <= 1)
    return contacts


def tip_neighbors(lanes, collector):
    index = np.arange(lanes)
    if collector == "direct":
        return index, index
    if collector == "open":
        return np.maximum(index - 1, 0), np.minimum(index + 1, lanes - 1)
    return (index - 1) % lanes, (index + 1) % lanes


def opposed_drive(current, contacts):
    opposite = np.stack((current[:, 1] @ contacts.T, current[:, 0] @ contacts), axis=1)
    return np.maximum(current - opposite, 0)


def step(stages, tip, inputs, contacts, neighbors):
    # All stages and collectors read the preceding tick.
    sources = np.concatenate((inputs[None], stages[:-1]))
    drive = opposed_drive(stages[-1], contacts)
    left, right = neighbors
    tip[:] = LEAK * drive + (1 - LEAK) * (tip[..., left] + tip[..., right]) * 0.5
    stages += LEAK * (sources - stages)
    return tip[..., 0]


def run(pairs, prime, noise, gains, contacts, neighbors):
    n, _, lanes = gains.shape
    stages = np.zeros((3, n, 2, lanes))
    tip = np.zeros((n, 2, lanes))
    if prime is not None:
        for _ in range(TICKS):
            step(stages, tip, prime[..., None] * gains, contacts, neighbors)
    return np.stack([
        step(stages, tip, pairs[..., None] * gains + tick_noise, contacts, neighbors).copy()
        for tick_noise in noise
    ])


def tests():
    stock = fixtures()
    fine = stock["fine"]
    direction = np.sign(fine[:, 0] - fine[:, 1])
    history = np.concatenate((fine, fine[direction == 0]))
    prior_side = np.r_[np.where(direction > 0, -1, 1), -np.ones(np.sum(direction == 0))]
    prime = 0.75 * np.stack((prior_side, -prior_side), axis=1)
    return {**{name: (stock[name], None) for name in ("clean", "fine", "wide")},
            "noise": (fine, None), "mismatch": (fine, None), "stream": (history, prime)}


def score(trace, pairs):
    active = trace > THRESHOLD
    output = np.where(active.all(axis=-1), 2, active[..., 0].astype(int) - active[..., 1])
    expected = np.sign(pairs[:, 0] - pairs[:, 1]).astype(int)
    ok = output == expected
    stable = np.logical_and.accumulate(ok[::-1], axis=0)[::-1]
    settle = np.where(stable.any(axis=0), stable.argmax(axis=0) + 1, 0)
    return dict(ok12=int(ok[11].sum()), ok24=int(ok[-1].sum()),
                ties_quiet=int((ok[-1] & (expected == 0)).sum()),
                conflicts24=int((output[-1] == 2).sum()), settle=settle.tolist(),
                out12=trace[11].tolist(), out24=trace[-1].tolist())


def world(seed, lanes, cases):
    rng = np.random.default_rng(seed)
    jitter = rng.uniform(-0.03, 0.03, (3, lanes, 3))
    layouts = {
        name: (points, facing_sockets(points), tip_neighbors(lanes, collector))
        for name, (embedding, collector) in ARMS.items()
        for points in (geometry(lanes, jitter, embedding),)
    }
    expected_mates = np.eye(lanes, dtype=bool)
    results = {name: dict(points=points.tolist(), contacts=contacts.astype(int).tolist(),
                          neighbors=[side.tolist() for side in neighbors], exams={})
               for name, (points, contacts, neighbors) in layouts.items()}
    for name, (_, contacts, _) in layouts.items():
        assert np.array_equal(contacts, expected_mates if name != "separated" else np.zeros_like(contacts))

    replay = {}
    for exam, (pairs, prime) in cases.items():
        shape = (len(pairs), 2, lanes)
        gains = np.ones(shape)
        if exam == "mismatch":
            gains = np.broadcast_to(rng.uniform(0.99, 1.01, (2, lanes)), shape)
        noise = (rng.uniform(-0.004, 0.004, (TICKS, *shape)) if exam == "noise"
                 else np.zeros((TICKS, *shape)))
        traces = {name: run(pairs, prime, noise, gains, contacts, neighbors)
                  for name, (_, contacts, neighbors) in layouts.items()}
        assert np.array_equal(traces["ring"], traces["parallel"])
        if exam in ("clean", "fine", "wide"):
            _, contacts, neighbors = layouts["ring"]
            swapped = run(pairs[:, ::-1], None, noise, gains, contacts, neighbors)
            assert np.array_equal(traces["ring"], swapped[..., ::-1])
        for name, trace in traces.items():
            results[name]["exams"][exam] = score(trace, pairs)
        if seed == 11 and lanes == 8 and exam in ("stream", "noise", "mismatch"):
            # Replay a fixed positive fine gap and a positive common-mode tie.
            examples = np.flatnonzero(np.all(pairs == [0.75, 0.75], axis=1))[:1]
            examples = [int(x) for x in examples] + [
                int(np.flatnonzero(np.all(pairs == [0.75, 0.75 - 1 / 128], axis=1))[0])]
            replay[exam] = [
                dict(inputs=pairs[i].tolist(), prior=None if prime is None else prime[i].tolist(),
                     traces={name: trace[:, i].tolist() for name, trace in traces.items()})
                for i in examples
            ]
        if exam == "mismatch":
            mismatch_gains = gains[0].tolist()
    return dict(seed=seed, lanes=lanes, mismatch_gains=mismatch_gains, arms=results), replay


def main():
    cases = tests()
    worlds = []
    replay = {}
    for seed, lanes in product(SEEDS, LANES):
        result, examples = world(seed, lanes, cases)
        worlds.append(result)
        replay.update(examples)
    report = dict(threshold=THRESHOLD, reach=REACH, ticks=TICKS, leak=LEAK,
                  fixtures={name: dict(pairs=pairs.tolist(), prime=None if prime is None else prime.tolist())
                            for name, (pairs, prime) in cases.items()},
                  worlds=worlds, replay=replay)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"chevron_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    for name in ARMS:
        print(name, {
            exam: (sum(row["arms"][name]["exams"][exam]["ok12"] for row in worlds),
                   sum(row["arms"][name]["exams"][exam]["ok24"] for row in worlds),
                   len(pairs) * len(worlds))
            for exam, (pairs, _) in cases.items()
        })
    print(path)


if __name__ == "__main__":
    main()
