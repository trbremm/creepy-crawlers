"""Compare profile retention under geometric splitting and frozen relay growth."""
import argparse
import json
from math import fsum
from pathlib import Path

from .pascal_matched import SIGNS, check, measure, one_relay, quiet_chain, resume


def spread(start, depth):
    rows = [start]
    for n in range(start["depth"]+1, depth+1):
        signs = []
        for sign in SIGNS:
            values = [0., *rows[-1][sign], 0.]
            signs.append([(a+b)/2 for a, b in zip(values, values[1:])])
        rows.append(measure(n, *signs))
    return rows


def profile(row):
    return [(x-y)/(2*row["gain"]) for x, y in zip(row["positive"], row["negative"])]


def run():
    source = Path(__file__).with_name("results") / "pascal_matched16.json"
    previous = json.loads(source.read_text())
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    result = {}
    for kernel in ("delay", "relay"):
        arms = {}
        for label in ("none", "9-12"):
            ref = previous[label+"@none"]
            start = ref[0]
            if kernel == "delay":
                rows = spread(start, 32)
                if any(abs(r["gain"]-start["gain"]) > 1e-12 for r in rows):
                    raise ValueError("Mass drift in pure split")
            else:
                rows = resume(runner, quiet, start)
                check(rows[:5], ref)
            arms[label] = rows
        contrasts = []
        for a, b in zip(arms["none"], arms["9-12"], strict=True):
            separation = fsum(abs(x-y) for x, y in zip(profile(a), profile(b)))/2
            contrasts.append(dict(depth=a["depth"], separation=separation,
                                  advantage=a["error"]-b["error"]))
        result[kernel] = dict(arms=arms, contrasts=contrasts)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = run()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=1, allow_nan=False)
    print("Depth   Delay gap  Relay gap   Delay advantage   Relay advantage")
    for a, b in zip(result["delay"]["contrasts"], result["relay"]["contrasts"]):
        print(f"{a['depth']:5} {a['separation']:11.4%} {b['separation']:10.4%}"
              f" {a['advantage']:17.4%} {b['advantage']:17.4%}")
