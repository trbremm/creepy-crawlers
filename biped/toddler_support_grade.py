"""Graded third transfer on the frozen recovery clock."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_support import score
from toddler_touch import SupportTouch, support_groups

LEVELS = (.2, 0., .5)


def run_world(world, observe=None):
    seed, flip = world
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    assert trial.dt == .002
    x, targets = alternating_pair()
    lift, plant = ("right", "left") if flip else ("left", "right")
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    touch = SupportTouch(trial.b.model)
    rows = []
    for amount in LEVELS if observe is None else (.2,):
        commands, prefix = sha256(), sha256()
        pressure = {}

        def ease(t, i):
            return amount * max(0., min(1., (580-2*i)/220)) if i >= 80 else 0.

        def adjust(t, i, target):
            local = i - 4000
            if 370 < local < 695:
                target[cols] += wave[local] * change
            commands.update(target.tobytes())
            if i <= 4080:
                for values in (t.b.data.qpos, t.b.data.qvel, t.b.data.ctrl):
                    prefix.update(values.tobytes())
                if i >= 4000 and i % 10 == 0:
                    loads = support_groups(touch.read(t.b.data))
                    pressure[2*i-2] = [(loads[lift+"_"+k] - loads[plant+"_"+k])/t.weight
                                       for k in ("rear", "palm")]
            if observe is not None:
                observe(t, i, plant, flip)

        frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                           ease=ease, diagnostic=adjust, third_advance="stiffness")
        if amount == .2:
            neutral = frames
        else:
            assert frames[:4081] == neutral[:4081]
            assert prefix.hexdigest() == rows[0]["prefix"]
            assert pressure == rows[0]["pressure"]
        rows.append(dict(seed=seed, flip=flip, amount=amount, targets=commands.hexdigest(),
                         prefix=prefix.hexdigest(), pressure=pressure, **score(frames, trial.dt, 3)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    worlds = [(seed, flip) for seed in args.seeds for flip in (False, True)]
    with args.out.open("x") as out, ProcessPoolExecutor(args.workers) as pool:
        for rows in pool.map(run_world, worlds):
            for r in rows:
                print(json.dumps(r, allow_nan=False), file=out, flush=True)
                s = r["scores"][-1]
                print(r["seed"], r["flip"], r["amount"], r["through_touchdown"],
                      s["seconds"], s["first_loss"], r["first_violation"], flush=True)


if __name__ == "__main__":
    main()
