"""Can local fore-aft pressure stabilize the toddler's quiet tuck?"""
import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch
from toddler_rear_brace import RearBrace, evaluate
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial


class PitchBrace:
    def __init__(self, joint, gain, shelf=None, reference=None, local_landing=False):
        self.joint = joint
        self.gain = gain
        self.rear = RearBrace(1, shelf)
        self.reference = reference
        self.samples = []
        self.error = 0.
        self.local_landing = local_landing
        self.landing_samples = []
        self.filter_mass = 0.

    def __call__(self, t, touch):
        command = self.rear(t, touch)
        difference = sum(touch[s+"_palm"]-touch[s+"_rear"] for s in ("left", "right"))
        if self.local_landing and 1.50 <= t <= 1.70:
            self.landing_samples.append(difference)
        if .30 <= t <= .50:
            self.samples.append(difference)
        if t > .50:
            if self.reference is None:
                self.reference = float(np.mean(self.samples))
            alpha = 1-np.exp(-.02/.1)
            self.error += alpha*(difference-self.reference-self.error)
            self.filter_mass += alpha*(1-self.filter_mass)
            if self.local_landing and t > 1.70:
                # Recenter the same filtered history without restarting the filter.
                new_reference = float(np.mean(self.landing_samples))
                self.error += self.filter_mass*(self.reference-new_reference)
                self.reference = new_reference
                self.local_landing = False
        pitch = float(np.clip(self.gain*self.error, -.16, .16)) if t >= 1.8 else 0.
        for side in ("left", "right"):
            command[side+"_"+self.joint+"_pitch"] = pitch
        return command


def run(trial, seed, flip, joint, gain, test, shelf=None, landing=None, offsets=None, reference=None,
        local_landing=False):
    quiet = landing is None
    params = {} if quiet else landing
    x = np.zeros(len(NAMES)) if quiet else offsets
    brace = PitchBrace(joint, gain, shelf, reference, local_landing)
    frames = trial.run(x, seed, flip, full=True, test=test, pressure_response=brace, **params)
    dt = trial.dt if test else trial.dt*10
    result = evaluate(frames, dt, quiet)
    sample = frames[round(3.4/dt)]
    row = dict(seed=seed, flip=flip, joint=joint, gain=gain, reference=brace.reference,
               forward_340=-1000*sample["back"], lateral_340=1000*sample["shift"], **result)
    if test:
        row["frames"] = frames[::10]
    return row


def rank(group):
    rows = group["rows"]
    return (sum(r["sustained"] for r in rows),
            min(r["first_violation"] or 6 for r in rows),
            -max(abs(r["forward_340"]) for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    trial = Trial(return_advance=.12, duration=6., touch=True)
    grid = []
    choices = [("hip", 0.)] + [(j, s*g) for j,s,g in product(
        ("hip","shoulder"), (-1,1), (.001,.003,.006,.012))]
    for joint,gain in choices:
        rows = [run(trial, seed, False, joint, gain, False) for seed in (101,103,107)]
        grid.append(dict(joint=joint, gain=gain, rows=rows))
        print(joint, gain, rank(grid[-1]), flush=True)
    best = max(grid[1:], key=rank)
    joint, gain = best["joint"], best["gain"]
    runs = []
    for mode, scale in (("zero",0), ("selected",1), ("reverse",-1)):
        for seed in (6471,6473,6477):
            for flip in (False, True):
                row = run(trial, seed, flip, joint, scale*gain, True)
                row["mode"] = mode
                runs.append(row)
                if not flip:
                    print(mode, seed, row["first_violation"], row["sustained"],
                          round(row["forward_340"],2), round(row["lateral_340"],2), flush=True)
    with args.out.open("x") as file:
        json.dump(dict(grid=grid, selected=[joint,gain], runs=runs, dt=trial.dt,
                       points=json.loads(BASELINE.read_text())["points"]), file, allow_nan=False)


if __name__ == "__main__":
    main()
