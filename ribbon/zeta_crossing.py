"""Screen directional sockets where multiple zeta returns share a point."""

import argparse
import json
from pathlib import Path

import mpmath
import numpy as np


def headings(count):
    angles = []
    for index in range(1, count + 1):
        zero = float(mpmath.zetazero(index).imag)
        arrival = -complex(mpmath.zeta(complex(0.5, zero - 0.0001)))
        angles.append(np.angle(arrival))
    return np.array(angles)


def evaluate(angles, offsets, turns, cone):
    count = len(angles)
    source = offsets[:, :count]
    target = 0.85 * np.exp(1j * angles) + offsets[:, count:2 * count]
    heading = np.exp(1j * (angles + turns[:, :count]))
    delta = target[:, :, None] - source[:, None, :]
    distance = np.abs(delta)
    coupling = np.maximum(0, 1 - (distance / 2.25) ** 2) ** 2
    if cone is not None:
        cosine = (delta * heading[:, None, :].conj()).real / np.maximum(distance, 1e-9)
        coupling *= cosine >= np.cos(np.deg2rad(cone))
    total = coupling.sum(-1)
    received = total > 0
    share = coupling.diagonal(axis1=1, axis2=2) / np.where(received, total, 1)
    return dict(reads=share.size, isolated=int((share >= 0.95).sum()),
                silent=int((~received).sum()), wrong_share_sum=float((received - share).sum()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tangents = headings(10)
    rows = []
    for count in (2, 3):
        for start in range(8):
            curve = tangents[start:start + count]
            even = curve[0] + np.arange(count) * (2 * np.pi / count)
            for seed in (0, 1, 2, 3):
                draws = 16 if seed else 1
                rng = np.random.default_rng(4110 + seed)
                offsets = 0.05 * (rng.normal(size=(draws, 2 * count))
                                  + 1j * rng.normal(size=(draws, 2 * count)))
                turns = np.deg2rad(5) * rng.normal(size=(draws, count))
                if seed == 0:
                    offsets.fill(0)
                    turns.fill(0)
                for geometry, angles in (("zeta", curve), ("even", even)):
                    for cone in (None, 15, 25, 40):
                        rows.append(dict(first_zero=start + 1, senders=count, seed=seed,
                                         geometry=geometry, cone=cone,
                                         **evaluate(angles, offsets, turns, cone)))
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(dict(tangents_degrees=np.rad2deg(tangents).tolist(), trials=rows), file,
                  allow_nan=False, separators=(",", ":"))
        file.write("\n")


if __name__ == "__main__":
    main()
