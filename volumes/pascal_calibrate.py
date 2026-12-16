"""Calibrate constant attenuation on the original shape's final mass only."""
import argparse
import json
from pathlib import Path

from .pascal_constant import controlled, compare, one_relay, quiet_chain, check

SOURCE = Path(__file__).with_name("results") / "pascal_order32.json"


def run():
    old = json.loads(SOURCE.read_text())
    reference = old["original"]["arms"]["none"]
    target = reference[-1]["gain"]
    seed = old["fixed"]["multipliers"][0]
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    trials = [(seed, old["fixed"]["arms"]["none"])]
    x = .87
    for _ in range(4):
        rows = controlled(runner, quiet, reference[0], [None]+[x]*19, factors=True)
        trials.append((x, rows))
        residual = rows[-1]["gain"]-target
        if abs(residual) < .001*target:
            break
        prev, history = trials[-2]
        x -= residual*(x-prev)/(rows[-1]["gain"]-history[-1]["gain"])
    chosen, history = trials[-1]
    factors = dict(calibrated=chosen, halfway=(chosen+seed)/2)
    result = compare({k: [None]+[v]*19 for k, v in factors.items()}, factors=True)
    check(result["calibrated"]["arms"]["none"], history)
    return dict(trials=trials, factors=factors, results=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    data = run()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(data, file, indent=1, allow_nan=False)
    print("Calibration", [(x, rows[-1]["gain"]) for x, rows in data["trials"]])
    for key, group in data["results"].items():
        print(key, data["factors"][key], group["separation"],
              [(r[-1]["gain"], r[-1]["error"]) for r in group["arms"].values()])
