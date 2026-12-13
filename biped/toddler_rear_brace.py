"""Connect local rear pressure to the live lower-spine target after return."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from toddler_live_pressure_brace_probe import ShelfPressure, fieldpart
from toddler_pressure_brace_probe import GAIN, CAP, pressure_join
from toddler_planted_hold import score
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


class RearBrace:
    def __init__(self, sign, shelf=None):
        self.sign = sign
        self.shelf = shelf

    def __call__(self, time, touch):
        pairs = pressure_join(touch) if self.shelf is None else self.shelf.pairs(touch)
        roll = float(np.clip(self.sign * GAIN * pairs[1], -CAP, CAP))
        return {"spine_lower_roll": roll if time >= 1.8 else 0.}


def evaluate(frames, dt, quiet):
    result = score(frames, dt)
    if quiet:
        result["sustained"] = (result["original"]["recovered"] and
                               result["first_violation"] is None and result["final_loaded"] >= .8)
    result.pop("cost")
    result["forward_mm"] = -1000*frames[round(2.6/dt)]["back"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    trial = Trial(return_advance=.12, duration=6., touch=True)
    part = fieldpart.load("fsum_L1H3_s1")
    runs = []
    for quiet in (False, True):
        options = {} if quiet else dict(landing=source["landing"], planted=source["selected"])
        for mode in ("off", "negative", "positive", "shelf"):
            rows = []
            for seed in (6441, 6443, 6447):
                for flip in (False, True):
                    shelf = ShelfPressure(part, 19) if mode == "shelf" else None
                    brace = None if mode == "off" else RearBrace(1 if mode == "positive" else -1, shelf)
                    frames = trial.run(np.zeros(len(offsets)) if quiet else offsets, seed, flip,
                                       test=True, pressure_response=brace, **options)
                    result = evaluate(frames, trial.dt, quiet)
                    if mode != "off":
                        prior = runs[24*int(quiet)+len(rows)]["frames"]
                        assert all(a["loads"] == b["loads"] for a,b in
                                   zip(frames[:901:10], prior[:91]))
                    rows.append(dict(quiet=quiet, mode=mode, seed=seed, flip=flip,
                                     **result, frames=frames[::10]))
            runs.extend(rows)
            print(quiet, mode, [(r["first_violation"], round(r["lateral_mm"],1),
                                  round(r["forward_mm"],1)) for r in rows[::2]],
                  sum(r["original"]["recovered"] for r in rows),
                  sum(r["sustained"] for r in rows), flush=True)
    with args.out.open("x") as file:
        json.dump(dict(points=base["points"], dt=trial.dt, gain=GAIN, cap=CAP, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
