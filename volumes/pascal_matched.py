"""Resume Pascal first arrivals from a saved row 12, with matched amplitudes."""
import argparse
import json
from itertools import product
from pathlib import Path

from .pascal_director import one_relay, replay
from .pascal_quarters import measure

SOURCE = Path(__file__).with_name("results") / "pascal_quarters16.json"
SIGNS = ("positive", "negative")


def quiet_chain(runner, depth, *, delay=0):
    quiet = [[0.] * (delay+1)]
    for _ in range(depth):
        quiet.append(replay(runner, quiet[-1]))
    return quiet


def resume(runner, quiet, start):
    # Before first arrival the entire input history equals the quiet chain.
    rows = [start]
    for n in range(start["depth"]+1, len(quiet)):
        signs = []
        for sign in SIGNS:
            padded = [0., *rows[-1][sign], 0.]
            arrivals = []
            for l, r in zip(padded, padded[1:]):
                inputs = quiet[n-1].copy()
                inputs[-1] += (l+r)/2
                arrivals.append(replay(runner, inputs)[-1]-quiet[n][-1])
            signs.append(arrivals)
        rows.append(measure(n, *signs))
    return rows


def scale(row, factor):
    return measure(row["depth"], *[[factor*x for x in row[s]] for s in SIGNS])


def check(rows, expected):
    for a, b in zip(rows, expected, strict=True):
        for sign in SIGNS:
            if max(abs(x-y) for x, y in zip(a[sign], b[sign], strict=True)) > 1e-10:
                raise ValueError(f"Replay mismatch at {a['depth']} for {sign}")


def run():
    previous = json.loads(SOURCE.read_text())
    runner = one_relay()
    quiet = quiet_chain(runner, 16)
    arms = {}
    for shape, strength in product(("none", "9-12"), repeat=2):
        row = previous[shape][11]
        target = previous[strength][11]["gain"]
        start = scale(row, target/row["gain"])
        if abs(start["gain"]-target) > 1e-12 or abs(start["error"]-row["error"]) > 1e-12:
            raise ValueError("Gain intervention changed the profile or missed the target")
        rows = resume(runner, quiet, start)
        if shape == strength:
            check(rows, previous[shape][11:])
        arms[f"{shape}@{strength}"] = rows
    return arms


def report(arms):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(arms, file, indent=1, allow_nan=False)
    print("Shape@gain      Gain12   Error12   Gain16   Error16")
    for key, rows in arms.items():
        print(f"{key:14} {rows[0]['gain']:7.4f} {rows[0]['error']:9.4%} "
              f"{rows[-1]['gain']:8.4f} {rows[-1]['error']:9.4%}")


if __name__ == "__main__":
    report(run())
