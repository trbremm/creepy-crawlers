"""Live local pressure capture and fixed-input warning replay after landing."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from toddler_live_pressure_brace_probe import CHECKPOINTS, NEWTONS_PER_UNIT
from toddler_support_replay import field_traces, fieldpart, replay
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


def warning(trace, cutoff, flip):
    sign = -1 if flip else 1
    result = []
    for pair in trace:
        streak = 0
        time = None
        for k, value in enumerate(pair):
            t = round(.02*k, 3)
            if t >= cutoff:
                break
            streak = streak+1 if t >= 1.8 and sign*value >= .08 else 0
            if streak == 3:
                time = t
                break
        result.append(time)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = json.loads(BASELINE.with_name("toddler_planted_hold.json").read_text())
    trial = Trial(return_advance=.12, duration=4., touch=True)
    runs = []
    for quiet in (False, True):
        for seed in (6411, 6413, 6417):
            for flip in (False, True):
                options = {} if quiet else dict(landing=source["landing"], planted=source["selected"])
                frames = trial.run(np.zeros(len(offsets)) if quiet else offsets, seed,
                                   flip, test=True, **options)
                cutoff = next((f["t"] for f in frames if f["extra"] or
                               f["tilt"] > .45 or f["drop"] > .08), 4.002)
                def pairs(key):
                    return np.array([[[f[key][side+"_"+region] for side in ("left","right")]
                                      for f in frames[::10]] for region in ("palm","rear")])
                local = pairs("touch_n")/trial.weight
                floor = pairs("loads")
                def times(x):
                    return warning(x[...,0]-x[...,1], cutoff, flip)
                valid = np.arange(local.shape[1])*.02 < cutoff
                runs.append(dict(seed=seed, flip=flip, quiet=quiet, cutoff=cutoff,
                                 touch=times(local), diagnostic=times(floor),
                                 max_error=float(np.max(abs(local-floor)[:,valid])),
                                 local=local.tolist(), floor=floor.tolist(), fields=[]))
    inputs = np.array([r["local"] for r in runs])*trial.weight/NEWTONS_PER_UNIT
    orientations = np.concatenate((inputs, inputs[..., ::-1]))
    arrows = field_traces(np.clip(orientations, 0., .5))
    controls = []
    for _, checkpoint, placement in CHECKPOINTS:
        out = replay(fieldpart.load(f"fsum_L1H3_s{checkpoint}"), 1., placement, arrows)
        assert np.array_equal(out[0], out[2])
        # Reverse the same two local readings, independently of the other trial.
        direct, mirror = np.split(out[1], 2)
        error = np.max(abs(direct-mirror*[-1,1]), axis=(0,1,2))
        paired = .5*(direct+mirror*[-1,1])*NEWTONS_PER_UNIT/trial.weight
        reflected = paired[np.arange(len(runs)) ^ 1]
        physical = np.max(abs(paired-reflected*[-1,1]), axis=(0,1,2))
        controls.append(dict(checkpoint=checkpoint, placement=placement,
                             raw_swap_error=error.tolist(), physical_error=physical.tolist(),
                             double_equals_straight=True))
        for r, row in zip(runs, paired):
            r["fields"].append(dict(checkpoint=checkpoint,
                                    warning=warning(row[...,0], r["cutoff"], r["flip"]),
                                    paired=row.tolist()))
    for r in runs:
        print(r["seed"], r["flip"], r["quiet"], r["cutoff"], r["touch"], r["diagnostic"],
              round(r["max_error"],6), [x["warning"] for x in r["fields"]])
    print(controls)
    with args.out.open("x") as file:
        json.dump(dict(weight_n=trial.weight, controls=controls, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
