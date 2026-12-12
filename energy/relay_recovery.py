"""Fit on one empty-to-full trace. Test on draining and separate touch histories."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

import touch_relay as rig


def holdout(seed=2310):
    rng = np.random.default_rng(seed)
    examples = {}
    for i in range(32):
        length = rng.integers(12, 37)
        pulses = rng.choice([0., .2, .4, .8, 1., .11, .31, .69], size=length)
        pulses[rng.random(length) < .35] = 0.
        examples[f"fresh{i+1}"] = pulses.tolist() + [0.]*int(rng.integers(20))
    return examples


@torch.no_grad()
def measure(seed, fresh):
    tw = rig.twoway
    tape = tw.Tape(tw.lib.load(f"twoway_s{seed}"), 10, 1, seed, 1)

    def shift(up):
        tape.step(torch.tensor([up]), torch.tensor([tw.FULL if up else -tw.FULL]))

    def trace(up):
        for _ in range(14):
            shift(not up)
        rows = []
        for event in range(11):
            count = event if up else 10-event
            arrow = tape.ar[0,1:-1].numpy().copy()
            target = np.arange(10) < count
            wrong = np.flatnonzero(np.where(target, arrow[:,0] <= 0, arrow[:,0] >= 0))
            rows.append(dict(count=count, arrows=arrow.tolist(), wrong_slices=(wrong+1).tolist(),
                             mean_x=float(arrow[:,0].mean()),
                             slice_mae=float(np.abs(arrow[:,0]-np.where(target,tw.FULL,-tw.FULL)).mean())))
            if event < 10:
                shift(up)
        return rows

    fill, drain = trace(True), trace(False)
    centers = [row["mean_x"] for row in fill]
    assert np.all(np.diff(centers)>0), "ambiguous inverse: fill readout is not monotone"

    def calibrated(x):
        return np.interp(x, centers, np.arange(11)*.2)

    for row in drain:
        row["decoded"] = float(calibrated(row["mean_x"]))
    def read_tensor(x):
        return x.new_tensor(calibrated(x.numpy()))
    return dict(seed=seed, fill=fill, drain=drain,
                familiar=rig.trial(seed, rig.histories(), read_tensor),
                fresh=rig.trial(seed, fresh, read_tensor))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    fresh = holdout()
    data = dict(histories=fresh, trials=[measure(s,fresh) for s in (1,2,3)])
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False, separators=(",",":"))
