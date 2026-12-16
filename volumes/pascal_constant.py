"""Control paired Pascal row mass offline. Run python -B -S -m volumes.pascal_constant."""
import argparse
import json
from math import fsum
from pathlib import Path

from .pascal_matched import one_relay, quiet_chain, resume, scale, check
from .pascal_persistence import profile

SOURCE = Path(__file__).with_name("results") / "pascal_persistence32.json"
TARGET = 2.9760581152840753


def controlled(runner, quiet, start, targets, *, factors=False):
    rows = [start]
    for depth, target in enumerate(targets, 12):
        before = rows[-1]
        drive = before
        if target is not None:
            multiplier = target if factors else target / before["gain"]
            drive = scale(before, multiplier)
        if not factors and target is not None and abs(drive["gain"]-target) > 1e-12:
            raise ValueError("Mass mismatch")
        if abs(drive["error"]-before["error"]) > 1e-12:
            raise ValueError("Shape changed while matching mass")
        after = resume(runner, quiet[:depth+2], drive)[1]
        after["input_gain"] = drive["gain"]
        rows.append(after)
    return rows


def compare(schedules, *, factors=False):
    previous = json.loads(SOURCE.read_text())
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    result = {}
    for name, targets in schedules.items():
        if len(targets) != 20:
            raise ValueError("Expected 20 input masses for rows 13 through 32")
        arms = {}
        for label, ref in previous["relay"]["arms"].items():
            rows = controlled(runner, quiet, ref[0], targets, factors=factors)
            if name == "free":
                check(rows, ref)
            else:
                check(rows[:2], ref[:2])
            arms[label] = rows
        a, b = [profile(arms[label][-1]) for label in ("none", "9-12")]
        gap = fsum(abs(x-y) for x, y in zip(a, b))/2
        result[name] = dict(arms=arms, separation=gap)
    return result


def report(result):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=1, allow_nan=False)
    print("Schedule      Original     Relief     Separation")
    for name, group in result.items():
        errors = [group["arms"][k][-1]["error"] for k in ("none", "9-12")]
        print(f"{name:12} {errors[0]:10.5%} {errors[1]:10.5%} {group['separation']:11.5%}")


if __name__ == "__main__":
    report(compare({"free": [None]*20, "constant": [None]+[TARGET]*19}))
