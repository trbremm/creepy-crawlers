"""Replay the second Pascal decision with python -B -S -m volumes.pascal_quarters."""
import argparse
import json
from math import comb, fsum, isfinite
from pathlib import Path

from .pascal_director import grow, one_relay


def measure(n, pos, neg):
    paired = [(p-m)/2 for p, m in zip(pos, neg, strict=True)]
    gain = fsum(paired)
    if not (gain > 0 and isfinite(gain) and min(paired) >= 0 and paired == paired[::-1]):
        raise ValueError(f"Invalid paired profile at row {n}")
    error = fsum(abs(x/gain-comb(n, k)/2**n) for k, x in enumerate(paired))/2
    return dict(depth=n, positive=pos, negative=neg, gain=gain, error=error)


def run():
    reference = Path(__file__).with_name("results") / "pascal_blocks16.json"
    previous = json.loads(reference.read_text())["arms"]
    runner = one_relay()
    arms = {}
    for name, block in (("none", ()), ("9-12", range(9, 13)),
                        ("13-16", range(13, 17)), ("both", range(9, 17))):
        pos, neg = [grow(runner, sign, block) for sign in (1, -1)]
        arms[name] = [measure(n, p, m) for n, (p, m) in enumerate(zip(pos, neg, strict=True), 1)]
    for name, source, end in (("none", "none", 16), ("both", "late", 16),
                              ("9-12", "late", 12), ("13-16", "none", 12)):
        if arms[name][:end] != previous[source][:end]:
            raise ValueError(f"Replay mismatch in {name} through row {end}")
    return arms


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    arms = run()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(arms, file, indent=1, allow_nan=False)
    print("Rows      Gain8   Gain12   Gain16   Error12   Error16")
    for name, rows in arms.items():
        print(f"{name:6}", *(f"{rows[i]['gain']:8.4f}" for i in (7, 11, 15)),
              *(f"{rows[i]['error']:9.4%}" for i in (11, 15)))
