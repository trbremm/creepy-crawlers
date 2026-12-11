"""Separate intrinsic ring wiring from ambient proximity on a matched pulse bench."""

from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np


SIZES = (8, 12, 16)
GAIN = 9 / 8
RADIUS = 1.10


def placements(n):
    angle = 2 * np.pi * np.arange(n) / n
    circle = np.stack((np.cos(angle), np.sin(angle)), axis=1) / (2 * np.sin(np.pi / n))
    x = np.arange(n // 2)
    fold = np.stack((np.concatenate((x, x[::-1])), np.repeat((0.0, 0.4), n // 2)), axis=1)
    tilt = np.array([[1.0, 0.0, 0.0], [0.0, 0.6, 0.8]])
    lift = np.zeros(n)
    lift[n // 2 + 1:-1] = 1.2
    return dict(circle_2d=circle, tilted_circle_3d=circle @ tilt,
                fold_2d=fold, tilted_fold_3d=fold @ tilt,
                separated_fold_3d=np.column_stack((fold, lift)))


def adjacency(coords, use_proximity):
    n = len(coords)
    indices = np.arange(n)
    delta = (indices[:, None] - indices[None, :]) % n
    ring = (delta == 1) | (delta == n - 1)
    graph = ring.copy()
    if use_proximity:
        distance = np.linalg.norm(coords[:, None] - coords[None, :], axis=2)
        graph |= (distance <= RADIUS) & ~np.eye(n, dtype=bool)
    return graph, int((graph & ~ring).sum() // 2)


def first_paths(graph):
    n = len(graph)
    distances = np.full((n, n), n, dtype=int)
    distances[graph] = 1
    np.fill_diagonal(distances, 0)
    for k in range(n):
        distances = np.minimum(distances, distances[:, k, None] + distances[None, k, :])
    return distances


def pulse(coords, use_proximity):
    graph, shortcuts = adjacency(coords, use_proximity)
    n = len(coords)
    sources = np.arange(n)
    opposite = (sources + n // 2) % n
    weights = GAIN * graph / graph.sum(axis=1, keepdims=True)
    state = np.eye(n)
    timeline = [state[opposite, sources].tolist()]
    for _ in range(n):
        state = weights @ state
        timeline.append(state[opposite, sources].tolist())
    first = np.argmax(np.asarray(timeline) > 0, axis=0)
    assert np.array_equal(first, first_paths(graph)[opposite, sources])
    assert np.allclose(weights @ np.ones(n), GAIN)
    spectrum = max(np.abs(np.linalg.eigvals(weights)))
    assert np.isclose(spectrum, GAIN)
    return dict(shortcuts=shortcuts, spectral_radius=float(spectrum), arrival=first.tolist(),
                opposite_trace=timeline, coordinates=coords.tolist(), adjacency=graph.astype(int).tolist())


def main():
    rows = []
    for n in SIZES:
        layouts = placements(n)
        intrinsic = {name: pulse(coords, False) for name, coords in layouts.items()}
        proximity = {name: pulse(coords, True) for name, coords in layouts.items()}
        reference = intrinsic["circle_2d"]
        for row in intrinsic.values():
            assert row["arrival"] == reference["arrival"] == [n // 2] * n
            assert row["opposite_trace"] == reference["opposite_trace"]
        for name, tilted in (("circle_2d", "tilted_circle_3d"), ("fold_2d", "tilted_fold_3d")):
            assert proximity[name]["opposite_trace"] == proximity[tilted]["opposite_trace"]
            assert proximity[name]["adjacency"] == proximity[tilted]["adjacency"]
        assert proximity["separated_fold_3d"]["shortcuts"] < proximity["fold_2d"]["shortcuts"]
        for use_proximity, results in ((False, intrinsic), (True, proximity)):
            for name, row in results.items():
                rows.append(dict(size=n, embedding=name, proximity=use_proximity, **row))
        print(n, [(name, r["shortcuts"], min(r["arrival"]), max(r["arrival"]))
                  for name, r in proximity.items()])

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = Path(__file__).with_name("results") / f"ring_geometry_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump(dict(gain=GAIN, radius=RADIUS, rows=rows), file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


if __name__ == "__main__":
    main()
