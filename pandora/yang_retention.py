"""Probe matched histories without modifying the physical pair or their checkpoints."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from statistics import mean

from .yang_lamp_worlds import read, reconnect, simulate


def report(runs):
    for label in runs[0]:
        print(label)
        for field in ("peak", "error"):
            pairs = [(r[label][0][field], r[label][1][field]) for r in runs]
            d = [x-y for x, y in pairs]
            print(field, *(round(mean(c), 5) for c in zip(*pairs)), round(mean(d), 5),
                  sum(v > 0 for v in d), sum(v < 0 for v in d),
                  d if field == "peak" else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("probe", choices=["delay", "rest", "swap", "parts", "matched", "long"])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    board, state = read(args.checkpoint, "yang")
    with ThreadPoolExecutor(4) as pool:
        runs = list(pool.map(lambda i: simulate(board, reconnect(state), i, args.probe), range(8)))
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(runs, f, allow_nan=False)
    report(runs)
