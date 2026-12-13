"""Run one Pascal growth decision from the project root with -m volumes.pascal_director."""
import argparse
import json
from math import comb, fsum, isfinite
from pathlib import Path

from .pascal_probe import one_relay

REFERENCE = Path(__file__).with_name("results") / "pascal_quiet16.json"
BLOCKS = {"none": (), "early": range(1, 9), "late": range(9, 17), "all": range(1, 17)}


def replay(runner, inputs):
    runner.reset()
    return [runner.step({"signal": x})["first"] for x in inputs + [0.]]


def grow(runner, pulse, block, *, delay=0):
    background = [0.] * (delay+1)
    row = [[0.]*delay + [pulse]]
    arrivals = []
    for n in range(1, 17):
        scale = 128 if n in block else 1
        quiet = replay(runner, background)
        padded = [background, *row, background]
        row = []
        for left, right in zip(padded, padded[1:]):
            drive = [b + ((x+y)/2-b)/scale for x, y, b in zip(left, right, background)]
            response = replay(runner, drive)
            row.append([b + scale*(v-b) for b, v in zip(quiet, response)])
        background = quiet
        arrivals.append([trace[-1]-quiet[-1] for trace in row])
    return arrivals


def decide(errors):
    if errors["none"] <= 0 or errors["all"] >= .1*errors["none"]:
        return "Check the quiet reference and pulse scaling before attributing broadening."
    if abs(errors["early"]-errors["late"]) <= .01:
        return "Compare four equal blocks. Neither half clearly wins."
    winner = min(("early", "late"), key=errors.get)
    if errors[winner] >= errors["none"]:
        return "Test interactions across the midpoint. Neither intervention alone helped."
    return f"Split the {winner} half in two and measure the gain entering each block."


def run():
    reference = {(r["pulse"], r["depth"]): r for r in json.loads(REFERENCE.read_text())
                 if r["kernel"] == "relay_avg_s3" and r["edge"] == "quiet"}
    runner = one_relay()
    arms = {}
    for name, block in BLOCKS.items():
        pos, neg = [grow(runner, sign, block) for sign in (1, -1)]
        rows = []
        for n, (p, m) in enumerate(zip(pos, neg, strict=True), 1):
            for sign, values in ((1, p), (-1, m)):
                if values != values[::-1] or not all(map(isfinite, values)):
                    raise ValueError(f"{name} row {n} invalid or asymmetric")
                if name in ("none", "all"):
                    factor = 128 if name == "all" else 1
                    ref = reference[sign/factor, n]
                    expected = [factor*(v-b) for v, b in zip(ref["raw"], ref["quiet"], strict=True)]
                    if any(abs(x-y) > 1e-10 for x, y in zip(values, expected, strict=True)):
                        raise ValueError(f"{name} row {n} failed replay for sign {sign}")
            diff = [x-y for x, y in zip(p, m)]
            mass = fsum(diff)
            if mass <= 0 or min(diff) < 0:
                raise ValueError(f"{name} row {n} lost a positive profile")
            error = fsum(abs(v/mass-comb(n, k)/2**n) for k, v in enumerate(diff))/2
            rows.append(dict(depth=n, positive=p, negative=m, gain=mass/2, error=error))
        arms[name] = rows
    return dict(arms=arms, next_test=decide({k: v[-1]["error"] for k, v in arms.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New JSON file for all arrivals")
    args = parser.parse_args()
    result = run()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=1, allow_nan=False)
    print("Relief   Gain at 8    Gain at 16    Paired shape error at 16")
    for name, rows in result["arms"].items():
        print(f"{name:6} {rows[7]['gain']:11.4f} {rows[-1]['gain']:13.4f} {rows[-1]['error']:21.6%}")
    print(result["next_test"])
