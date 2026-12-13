"""Clock-only third hold timing with frozen transfer pulse and shoulder landing."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_support import score
from toddler_support_landing import contact_history

ARMS = (None, "stiffness", "damping")


def run_world(world):
    seed, flip = world
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    assert trial.dt == .002
    x, targets = alternating_pair()
    lift, plant = ("right", "left") if flip else ("left", "right")
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    rows = []

    def ease(t, i):
        return .2 * max(0., min(1., (580-2*i)/220)) if i >= 80 else 0.

    for arm in ARMS:
        commands, prefix = sha256(), sha256()

        def adjust(t, i, target):
            local = i - 4000
            if 370 < local < 695:
                target[cols] += wave[local] * change
            commands.update(target.tobytes())
            if i <= 4440:
                for values in (t.b.data.qpos, t.b.data.qvel, t.b.data.ctrl):
                    prefix.update(values.tobytes())

        frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                           ease=ease, diagnostic=adjust, third_advance=arm)
        if arm is None:
            neutral = frames
        else:
            assert frames[:4441] == neutral[:4441]
            assert commands.hexdigest() == rows[0]["targets"]
            assert prefix.hexdigest() == rows[0]["prefix"]
        result = score(frames, trial.dt, 3)
        violation = result["first_violation"]
        trace = [[f[k] for k in ("t", "shift", "back", "tilt", "drop", "support")]
                 for f in frames[4000:5001:10]]
        rows.append(dict(seed=seed, flip=flip, advance=arm, targets=commands.hexdigest(),
                         prefix=prefix.hexdigest(), trace=trace,
                         contacts=contact_history(frames, plant, violation), **result))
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
                print(r["seed"], r["flip"], r["advance"], r["passed"], r["through_touchdown"],
                      r["scores"][-1]["seconds"], r["first_violation"], flush=True)


if __name__ == "__main__":
    main()
