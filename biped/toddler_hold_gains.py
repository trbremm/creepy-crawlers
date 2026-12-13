"""Separate local stiffness and damping after the supported lift."""
import argparse
import json
from pathlib import Path
import numpy as np
from toddler_palm_return import BASELINE
from toddler_rear_brace import evaluate
from toddler_weight_shift import NAMES, Trial


def setup():
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    landing = dict(landing=source["landing"], planted=source["selected"])
    return base["points"], offsets, landing


def assess(trial, frames, quiet):
    result = evaluate(frames, trial.dt, quiet)
    tail = frames[round(1.4/trial.dt):]
    result.update(clip_fraction=trial.clipped_ticks/len(tail),
                  final_tilt=tail[-1]["tilt"], final_drop=tail[-1]["drop"],
                  final_loads=tail[-1]["loads"],
                  last_peak_tilt=max(f["tilt"] for f in tail[-round(1/trial.dt):]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    points, offsets, landing = setup()
    trial = Trial(return_advance=.12, duration=6.)
    runs = []
    for quiet in (True, False):
        for gains in ((1,1),(2,1),(1,2),(2,2),(4,2)):
            rows = []
            for seed in (6601,6603,6607):
                for flip in (False,True):
                    frames = trial.run(np.zeros(len(offsets)) if quiet else offsets, seed, flip,
                                       test=True, hold_gains=gains, **({} if quiet else landing))
                    result = assess(trial, frames, quiet)
                    if gains != (1,1):
                        assert frames[:701:10] == runs[(0 if quiet else 30)+len(rows)]["frames"][:71]
                    rows.append(dict(quiet=quiet, gains=gains, seed=seed, flip=flip,
                                     **result, frames=frames[::10]))
            runs.extend(rows)
            print(quiet, gains, sum(r["original"]["recovered"] for r in rows),
                  sum(r["sustained"] for r in rows), [(r["first_violation"],
                  round(r["final_loaded"],2),round(r["final_tilt"],3),round(r["clip_fraction"],3))
                  for r in rows[::2]],flush=True)
    with args.out.open("x") as file:
        json.dump(dict(points=points, dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
