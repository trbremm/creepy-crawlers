"""Run the frozen observer cases independently through the scalar runner."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .engine import Compiler, Runner

FROZEN = "feee99a6f69eece9c00131f257ffe6c3fcc2e4fe1f5f0b15cd4e78b40c7fca14"


def measure(case):
    spec, report = case["observer"], case["report"]
    program = Compiler(case["descriptor"]).build(spec.get("parameters"))
    runner = Runner.from_program(program)
    for _, _, args in runner.steps:
        args[:] = [(s, d, float(v)) for s, d, v in args]
    stimulus = np.array([float(Fraction(p)) for p in spec["starts"]])
    zero = np.zeros_like(stimulus)
    const = [(program["inputs"][k][0], float(Fraction(v))) for k, v in spec["constants"].items()]
    slot = program["inputs"][spec["pulse"]][0]
    index = list(program["outputs"]).index(spec["output"])
    trace = []
    for t in range(6001):
        inputs = const + [(slot, stimulus if t == 0 else zero)]
        trace.append(runner.step(inputs, encode_output=False)[index])
    radius = float(Fraction(spec["radius"]))
    rows = []
    for pred, series in zip(report["predictions"], np.stack(trace).T, strict=True):
        observed = None
        match = None
        if pred["restoring"]:
            inside = np.abs(series-pred["reading"]) <= radius
            if inside.any():
                observed = int(np.argmax(inside))
            low, high = pred["ticks"]
            match = observed is not None and low <= observed <= high and bool(inside[observed:].all())
        rows.append(dict(pulse=pred["pulse"], observed=observed, match=match, final=float(series[-1])))
    return rows


def measure_pairs():
    root = Path(__file__).parent
    for case in json.loads((root/"results/distinctions_pairs.json").read_text()):
        spec = case["spec"]
        desc = json.loads((root/"examples"/(case["name"]+".json")).read_text())
        program = Compiler(desc).build()
        runner = Runner.from_program(program)
        for _, _, args in runner.steps:
            args[:] = [(s, d, float(v)) for s, d, v in args]
        pos = np.array([float(Fraction(p)) for p in spec["opposite_pairs"]])
        stimulus = np.r_[pos, -pos]
        const = [(program["inputs"][k][0], float(Fraction(v))) for k, v in spec["constants"].items()]
        slot = program["inputs"][spec["pulse"]][0]
        index = list(program["outputs"]).index(spec["output"])
        gaps = []
        for t in range(6001):
            values = runner.step(const+[(slot, stimulus if t == 0 else 0)], encode_output=False)[index]
            gaps.append(abs(values[:len(pos)]-values[len(pos):]))
        for forecast, series in zip(case["result"], np.stack(gaps).T, strict=True):
            below = np.flatnonzero(series < float(Fraction(spec["minimum_gap"])))
            tick = int(below[-1]+1) if len(below) else 0
            if tick == len(series):
                tick = None
            window = forecast["ticks"]
            match = tick is None if window is None else tick is not None and window[0] <= tick <= window[1]
            print(spec["output"], forecast["magnitude"], window, tick, match)
            yield dict(output=spec["output"], magnitude=forecast["magnitude"], observed=tick,
                       match=bool(match), max_gap=float(max(series)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    blob = Path(__file__).with_name("results").joinpath("distinctions_forecast.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(blob).hexdigest() != FROZEN:
        raise ValueError("Frozen experiment changed")
    results = {}
    for case in json.loads(blob):
        rows = results[case["name"]] = measure(case)
        print(case["name"], [r["observed"] for r in rows[:4]],
              "hits", sum(r["match"] is True for r in rows), "misses",
              [r for r in rows if r["match"] is False])
    results["pairs"] = list(measure_pairs())
    with args.out.open("x") as f:
        json.dump(results, f, indent=2, allow_nan=False)
    if any(r["match"] is False for rows in results.values() for r in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
