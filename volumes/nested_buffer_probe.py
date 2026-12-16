"""Measure write/erase isolation for two ring buffers inside a sampled shell."""

from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path

import numpy as np


SIZES, GAPS, SEEDS = (8, 12, 16), (0.25, 0.65, 1.10), (31, 47, 59)
ARMS = ("separate", "sockets", "proximity")
SHARE = 0.20


def coordinates(n, gap, seed):
    rng = np.random.default_rng(seed)
    rings = []
    for z in (-gap / 2, gap / 2):
        angle = rng.uniform(-np.pi, np.pi) + np.arange(n) * 2 * np.pi / n
        rings.append(np.column_stack((0.65 * np.cos(angle), 0.65 * np.sin(angle), np.full(n, z))))
    count = 4 * n
    z = 1 - (np.arange(count) + 0.5) * 2 / count
    phi = (np.pi * (3 - np.sqrt(5)) * np.arange(count)) + rng.uniform(-np.pi, np.pi)
    xy = np.sqrt(1 - z*z)
    shell = 1.05 * np.column_stack((xy * np.cos(phi), xy * np.sin(phi), z))
    points = np.vstack((*rings, shell))
    assert np.linalg.norm(points[:2*n], axis=1).max() < np.linalg.norm(shell, axis=1).min()
    return points


def wiring(n, points, ambient):
    size = len(points)
    labels = np.repeat((0, 1, 2), (n, n, size - 2*n))
    intrinsic = np.zeros((size, size))
    for k in range(2):
        sites = k*n + np.arange(n)
        intrinsic[sites, np.roll(sites, 1)] = 1
    shell = np.arange(2*n, size)
    intrinsic[shell, shell] = 0.85
    distances = np.linalg.norm(points[:, None] - points[None, :], axis=2)
    cross = (labels[:, None] != labels[None, :]) & (distances <= 0.85)
    if not ambient:
        cross[:] = False
    count = cross.sum(axis=1)
    mix = np.divide(cross, count[:, None], out=np.zeros_like(intrinsic), where=count[:, None] > 0)
    weights = (1 - SHARE * (count[:, None] > 0)) * intrinsic + SHARE * mix
    assert np.allclose(weights[:2*n].sum(axis=1), 1)
    return weights, cross


def program(n, first):
    # The outer write socket takes one tick. Direct controls replay the signal at the port.
    writes = [(None, 0.0)] * (1 + 6*n)
    for begin, region, value in ((0, first, 0.8), (2*n, 1-first, -0.6), (4*n, 1-first, 0.0)):
        writes[begin:begin + n] = [(region, value)] * n
    return writes


def run(n, gap, seed, first, arm):
    points = coordinates(n, gap, seed)
    weights, cross = wiring(n, points, arm == "proximity")
    commands = program(n, first)
    state = np.zeros(len(points))
    socket = (None, 0.0)
    rows = []
    for tick, (address, value) in enumerate(commands):
        state = weights @ state
        if arm == "separate":
            port = commands[tick-1] if tick else (None, 0.0)
        else:
            port = socket
            socket = (address, value)
        region, delivered = port
        if region is not None:
            state[region*n] = delivered
        rows.append(state.copy())
    states = np.array(rows)
    other = 1 - first
    a = states[:, first*n:(first+1)*n]
    b = states[:, other*n:(other+1)*n]
    errors = dict(retain=float(np.abs(a[n:] - 0.8).max()),
                  write=float(np.abs(b[3*n] + 0.6).max()),
                  erase=float(np.abs(b[5*n]).max()))
    return dict(n=n, gap=gap, seed=seed, first=first, arm=arm,
                errors=errors, passes=max(errors.values()) <= 0.08,
                cross_edges=int(cross.sum()),
                inner_cross_edges=int(cross[:2*n, :2*n].sum()),
                shell_peak=float(np.abs(states[:, 2*n:]).max()),
                trace=states.tolist())


def main():
    rows = []
    for n, gap, seed, first in product(SIZES, GAPS, SEEDS, (0, 1)):
        matched = [run(n, gap, seed, first, arm) for arm in ARMS]
        direct, named, _ = matched
        assert direct["trace"] == named["trace"] and direct["passes"] and named["passes"]
        rows.extend(matched)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = Path(__file__).with_name("results") / f"nested_buffer_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(rows, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
