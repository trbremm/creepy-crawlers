"""Replay paired spring-patch observations through the nested descriptor buffer."""

import argparse
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path

from engine import Compiler, inputs_for, run


HERE = Path(__file__).resolve().parent
WIDTH = 12
MARKS = (15, 25, 50)
MICRO = 10**6


def quantize(x):
    return str(Fraction(round(x * MICRO), MICRO))


def source(row):
    return dict(load=[quantize(x["strain"][0]) for x in row["readings"]],
                travel=[quantize(row["sign"] * x["travel"]) for x in row["readings"]])


def timeline(program, src):
    ticks = len(src["load"]) + 1
    return inputs_for(program, dict(name="replay", ticks=ticks, inputs={
        "capture": {"default": True},
        **{key: {"default": 0, "at": {str(t): x for t, x in enumerate(values)}}
           for key, values in src.items()},
    }))


def direct(src, t, travel_delay):
    values = []
    for name, delay in (("load", 1), ("travel", travel_delay)):
        for age in range(WIDTH):
            i = t - delay - age
            values.append(src[name][i] if 0 <= i < len(src[name]) else "0")
    return values


def read_window(row):
    load = sum(abs(Fraction(x)) >= Fraction(5, 100) for x in row[:WIDTH])
    travel = any(Fraction(x) >= Fraction(8, 100) for x in row[WIDTH:])
    return dict(load_samples=load, travel_confirmed=travel, loaded_waiting=load >= 8 and not travel)


def compare(trace, src, delay):
    mismatches = sum(x != direct(src, t, delay) for t, x in enumerate(trace))
    assert mismatches == 0
    unaligned = sum(x != direct(src, t, 1) for t, x in enumerate(trace))
    states = [read_window(x) for x in trace]
    first = next((t - 1 for t, x in enumerate(states) if x["travel_confirmed"]), None)
    return dict(wrong_when_read_as_aligned=unaligned, first_confirmation_source_tick=first,
                marks={str(t): states[t + 1] for t in MARKS})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readings", type=Path)
    args = parser.parse_args()
    descriptor = json.loads((HERE / "examples" / "reflex_history_buffer.json").read_text())
    programs = {delay: Compiler(descriptor).build({"travel_delay": delay}) for delay in (1, 2)}
    raw = json.loads(args.readings.read_text())
    rows, examples = [], {}
    for trial in raw["sensor"]:
        src = source(trial)
        row = {k: trial[k] for k in ("case", "mass", "sign", "seed", "moving")}
        for delay, program in programs.items():
            instream = timeline(program, src)
            trace = run(program, instream)
            row[str(delay)] = compare(trace, src, delay)
            if delay == 1 and trial["case"] not in examples:
                examples[trial["case"]] = dict(name=trial["case"], program=program,
                                               timeline=instream, trace=trace)
        rows.append(row)
    assert len(rows) == 144 and all(r["2"]["wrong_when_read_as_aligned"] > 0 for r in rows)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = HERE / "results" / f"reflex_history_{stamp}.json"
    with destination.open("x", encoding="utf-8") as file:
        json.dump(dict(source=args.readings.name, rows=rows, version=1, runs=list(examples.values())),
                  file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(destination)


if __name__ == "__main__":
    main()
