"""Reference movement from quiet tuck to a free palm and sustained support."""
import argparse
import json
from pathlib import Path
import numpy as np
from toddler_hold_gains import assess
from toddler_weight_shift import NAMES, POINTS, Trial
from toddler_rear_brace import evaluate

REFERENCE = json.loads(Path(__file__).with_name("toddler_return_reference.json").read_text())


def movement(quiet=False, original=False, *, planted_bias=True):
    """Keep the original landing by default, optionally omit the planted shoulder offset."""
    x = [REFERENCE["degrees"][n] for n in NAMES]
    targets = {} if quiet else {"landing": REFERENCE["landing"]}
    if not quiet and planted_bias:
        targets["planted"] = REFERENCE["planted"]
    targets["hold_gains"] = (1,1) if original else REFERENCE["hold_gains"]
    return np.zeros(len(x)) if quiet else x, targets


def alternating_pair():
    """Two attempts in continuous physics. Use the reference return advance and >=10 s."""
    x, targets = movement()
    targets.update(alternate_at=4., first_bias_scale=.75)
    return x, targets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    runs = []
    for original in (True, False):
        trial = Trial(return_advance=REFERENCE["return_advance"], duration=6 if original else 20)
        for quiet in (False, True):
            x, targets = movement(quiet, original)
            for seed in (6621,6623,6627):
                for flip in (False,True):
                    frames = trial.run(x, seed, flip, test=True, **targets)
                    result = assess(trial, frames, quiet)
                    six = evaluate(frames[:round(6/trial.dt)+1],trial.dt,quiet)
                    if not original:
                        assert frames[:701:10] == runs[len(runs)-12]["frames"][:71]
                    tail = frames[-round(5/trial.dt)-1:]
                    drift = 1000*np.ptp([[f["shift"], f["back"]] for f in tail],axis=0)
                    last_loss = max((f["t"] for f in frames if min(f["loads"].values())<=.01),
                                    default=None)
                    runs.append(dict(baseline=original, quiet=quiet, seed=seed, flip=flip,
                                     six=six["sustained"], last_loss=last_loss,
                                     tail_range_mm=drift.tolist(), **result, frames=frames[::10]))
                    print(original, quiet, seed, flip, result["original"]["seconds"],
                          six["sustained"], result["sustained"], result["first_violation"],
                          last_loss, drift.round(3), result["clip_fraction"], flush=True)
    with args.out.open("x") as file:
        json.dump(dict(reference=REFERENCE, points=POINTS, dt=trial.dt, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
