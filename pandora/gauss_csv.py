"""Local paired endpoint reader and independent descriptive checks."""
import argparse
import csv
import json
import math
import random
from statistics import mean, stdev, quantiles

from .gauss_calibration import ROOT, LAYOUTS, SEEDS, NAMES, offline


def load_pairs(stream):
    rows = csv.DictReader(stream)
    if rows.fieldnames != ["seed", "duration", "coarse", "fine"]:
        raise ValueError("Expected seed,duration,coarse,fine")
    pairs, seen, times = [], set(), set()
    for row in rows:
        key = (row["seed"] or "").strip()
        if not key or key in seen or None in row or None in row.values():
            raise ValueError("One complete pair per distinct seed required")
        seen.add(key)
        t, x, y = (float(row[k]) for k in ("duration", "coarse", "fine"))
        if not all(map(math.isfinite, (t, x, y))) or t <= 0:
            raise ValueError("Expected finite endpoints and positive duration")
        times.add(t)
        pairs.append((x, y))
    if len(times) != 1 or len(pairs) < 2:
        raise ValueError("Need at least two pairs at one common duration")
    return pairs


def effects(pairs):
    return stdev(y for x, y in pairs), mean(y-x for x, y in pairs)


def analyze(pairs, seed=11, layout=5):
    spread, shift = effects(pairs)
    if not (spread <= 1.5 and abs(shift) <= 1.5):
        raise ValueError("Outside bench range. Rescale both columns together and check units.")
    pupil = json.loads((ROOT/f"gauss/calibrated/pupil-{seed}.json").read_bytes())
    row = offline(pupil["gene"], saved=pupil["state"], worlds=[dict(pairs=pairs)],
                  layouts=[LAYOUTS[layout]])["rows"][0]
    rng = random.Random(2026)
    samples = [effects(rng.choices(pairs, k=len(pairs))) for _ in range(2000)]
    intervals = []
    for values in zip(*samples):
        q = quantiles(values, n=40, method="inclusive")
        intervals.append([q[0], q[-1]])
    return dict(pairs=len(pairs), sockets=LAYOUTS[layout], choices=row["path"],
                report=NAMES[row["report"]], fine_sd=spread, fine_minus_coarse=shift,
                paired_bootstrap_95=dict(fine_sd=intervals[0], fine_minus_coarse=intervals[1]),
                reference=NAMES[int(spread >= .5)+2*int(abs(shift) >= .5)])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--seed", type=int, choices=SEEDS, default=11)
    p.add_argument("--layout", type=int, choices=range(6), default=5)
    a = p.parse_args()
    with open(a.csv, encoding="utf-8-sig", newline="") as stream:
        print(json.dumps(analyze(load_pairs(stream), a.seed, a.layout), indent=2))
