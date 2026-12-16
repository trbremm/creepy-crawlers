"""Compare a local landing load reference with the quiet tuck calibration."""
import argparse
import json
from pathlib import Path

import numpy as np
from toddler_pitch_brace import run
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


def trend(frames):
    def window(start):
        samples = frames[start:start+5]
        return np.mean([[sum(f["touch_n"][s+"_palm"]-f["touch_n"][s+"_rear"]
                             for s in ("left","right")), -1000*f["back"]]
                        for f in samples], axis=0)
    return (window(126)-window(90)).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    landing = dict(landing=source["landing"], planted=source["selected"])
    trial = Trial(return_advance=.12, duration=6., touch=True)
    runs = []
    for mode, gain, local in (("zero",0.,False), ("quiet",.003,False),
                              ("local",.003,True), ("reverse",-.003,True)):
        for seed in (6521,6523,6527):
            for flip in (False,True):
                row = run(trial, seed, flip, "shoulder", gain, True, landing=landing,
                          offsets=offsets, reference=11.342, local_landing=local)
                row.update(mode=mode, trend_n_mm=trend(row["frames"]))
                if mode != "zero":
                    control = runs[len(runs)%6]["frames"]
                    assert all(a["loads"] == b["loads"] for a,b in
                               zip(control[:91], row["frames"][:91]))
                runs.append(row)
                if not flip:
                    print(mode, seed, round(row["reference"],2), row["first_violation"],
                          row["original"]["recovered"], row["sustained"], round(row["forward_mm"],2),
                          round(row["lateral_mm"],2), np.round(row["trend_n_mm"],2), flush=True)
    with args.out.open("x") as file:
        json.dump(dict(points=base["points"], dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
