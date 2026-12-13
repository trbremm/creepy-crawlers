"""Nudge the settled toddler toward and away from the returned palm."""
import argparse
import json
from pathlib import Path
import numpy as np
from toddler_hold_gains import assess
from toddler_return_reference import REFERENCE, movement
from toddler_weight_shift import Trial, POINTS


def nudge(direction, flip, strength=.05):
    def apply(t, tick, target):
        d = t.b.data
        active = round(4/t.dt) <= tick < round(4.1/t.dt)
        force = direction * (-1 if flip else 1) * strength * t.weight
        d.xfrc_applied[d.body("pelvis").id, 1] = force if active else 0.
    return apply


def horizontal(frames):
    return np.array([[f["shift"], f["back"]] for f in frames])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=12)
    start = round(4/trial.dt)
    runs = []
    for bias in (True, False):
        x, targets = movement(planted_bias=bias)
        for seed in (6651,6653,6657):
            for flip in (False,True):
                for direction in (0,1,-1):
                    frames = trial.run(x, seed, flip, test=True, **targets,
                                       diagnostic=nudge(direction, flip))
                    result = assess(trial, frames, False)
                    position = horizontal(frames)
                    if direction == 0:
                        control = position
                    np.testing.assert_array_equal(position[:start], control[:start])
                    displacement = 1000*np.linalg.norm(position-control, axis=1)
                    minimum = min(min(f["loads"].values()) for f in frames[start:])
                    row = dict(seed=seed, flip=flip, bias=bias, direction=direction,
                               peak_mm=float(displacement.max()), residual_mm=float(displacement[-1]),
                               min_support=minimum, **result)
                    print(bias,seed,flip,direction,row["sustained"],row["first_violation"],
                          round(minimum,3),round(row["peak_mm"],3),round(row["residual_mm"],3),flush=True)
                    runs.append(dict(**row, frames=[f for f in frames[::10]
                                                if seed == 6651 and not flip or 3.9 <= f["t"] <= 4.5]))
    with args.out.open("x") as file:
        json.dump(dict(reference=REFERENCE, points=POINTS, dt=trial.dt, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
