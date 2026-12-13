"""Fresh first arrivals for frozen Pascal attenuation schedules."""
import argparse
import json
from math import fsum
from pathlib import Path

from .pascal_constant import controlled, one_relay, quiet_chain
from .pascal_director import grow
from .pascal_matched import scale
from .pascal_persistence import profile
from .pascal_quarters import measure

SOURCE = Path(__file__).with_name("results") / "pascal_shared32.json"
FIXED = .8745850996959379


def inputs(runner, amplitude, *, delay=0):
    starts = {}
    for key, block in (("none", ()), ("9-12", range(9, 13))):
        starts[key] = measure(12, *(grow(runner, s*amplitude, block, delay=delay)[11]
                                   for s in (1, -1)))
    return starts


def evaluate(runner, quiet, raw, target, *, candidate=None, label_name="fixed",
             saved_reference=None):
    starts = {key: scale(row, target/row["gain"]) for key, row in raw.items()}
    for key, row in starts.items():
        if abs(row["gain"]-target) > 1e-12 or abs(row["error"]-raw[key]["error"]) > 1e-12:
            raise ValueError("Mass matching failed")
    reference = json.loads(SOURCE.read_text())["none"]["multipliers"]
    results = {}
    if candidate is None:
        candidate = [None]+[FIXED]*19
    for name, factors in (("reference", reference), (label_name, candidate)):
        if name == "reference" and saved_reference is not None:
            results[name] = saved_reference
            continue
        arms = {k: controlled(runner, quiet, start, factors, factors=True)
                for k, start in starts.items()}
        a, b = [profile(arms[label][-1]) for label in ("none", "9-12")]
        gap = fsum(abs(x-y) for x, y in zip(a, b, strict=True))/2
        results[name] = dict(arms=arms, separation=gap)
    a, b = results["reference"], results[label_name]
    diff = {"separation": b["separation"]-a["separation"]}
    failures = []
    if abs(diff["separation"]) > .002:
        failures.append("separation")
    for label in starts:
        x, y = a["arms"][label], b["arms"][label]
        if x[:2] != y[:2]:
            raise ValueError("Shared prefix mismatch")
        diff[label+"_error"] = y[-1]["error"]-x[-1]["error"]
        diff[label+"_mass"] = y[-1]["gain"]/x[-1]["gain"]-1
        for metric, tol in (("_error", .01), ("_mass", .05)):
            if abs(diff[label+metric]) > tol:
                failures.append(label+metric)
    return dict(raw=raw, target=target, schedules=results, differences=diff, failures=failures)


def run():
    runner = one_relay()
    quiet = quiet_chain(runner, 32)
    result = {}
    for amp in (.5, .75):
        raw = inputs(runner, amp)
        result[str(amp)] = evaluate(runner, quiet, raw, raw["none"]["gain"])
    return result


def report(results):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(results, file, indent=1, allow_nan=False)
    for label, record in results.items():
        print(label, record["target"], record["differences"], record["failures"])


if __name__ == "__main__":
    report(run())
