"""Does a planted shoulder offset arrest drift after the other hand returns?"""
import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np
from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def score(frames, dt):
    original = measure(frames[:round(3 / dt)+1], dt)
    bad = next((f["t"] for f in frames if f["tilt"] > .45 or
                f["drop"] > .08 or f["extra"]), None)
    extra = next((f["t"] for f in frames if f["extra"]), None)
    loaded = float(np.mean([min(f["loads"].values()) > .01
                            for f in frames if f["t"] >= frames[-1]["t"]-.30]))
    stable = original["freed"] and original["recovered"] and bad is None and loaded >= .8
    cost = np.mean([f["tilt"] + 5*np.hypot(f["shift"], f["back"])
                    + (min(f["loads"].values()) <= .01) + 2*bool(f["extra"])
                    for f in frames if f["t"] >= 2])
    return dict(original=original, first_violation=bad, first_extra=extra,
                lateral_mm=-1000*frames[round(2.6/dt)]["shift"],
                final_loaded=loaded, sustained=stable, cost=float(cost)+5*(not stable))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    landing = json.loads(BASELINE.with_name("toddler_long_return.json").read_text())["landing"]
    trial = Trial(return_advance=.12, duration=6.)
    grid = []
    for pair in product(range(-8, 9, 4), repeat=2):
        rows = []
        for seed in (101, 103, 107):
            frames = trial.run(offsets, seed, full=True, landing=landing, planted=pair)
            rows.append(dict(seed=seed, **score(frames, trial.dt*10)))
        grid.append(dict(pair=pair, worst=max(r["cost"] for r in rows), rows=rows))
    best = min(grid, key=lambda g: g["worst"])["pair"]
    print("pitch and roll", best, flush=True)
    runs = []
    for mode, command in (("zero", (0,0)), ("selected", best),
                          ("reverse", tuple(-x for x in best))):
        for seed in (6381, 6383, 6387):
            for flip in (False, True):
                frames = trial.run(offsets, seed, flip, test=True, landing=landing, planted=command)
                result = score(frames, trial.dt)
                if mode != "zero":
                    assert frames[:701:10] == runs[len(runs)%6]["frames"][:71]
                print(mode, seed, flip, result["original"]["recovered"], result["first_violation"],
                      result["first_extra"], round(result["lateral_mm"], 2), result["sustained"])
                runs.append(dict(mode=mode, seed=seed, flip=flip, planted=command,
                                 **result, frames=frames[::10]))
    with args.out.open("x") as file:
        json.dump(dict(landing=landing, grid=grid, selected=best, points=base["points"],
                       dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
