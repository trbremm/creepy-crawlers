"""Second planted bias with the frozen early-stiffness third transfer."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_support import score
from toddler_touch import SupportTouch, support_groups

BIASES = (3., 2.5, 3.5)


def run_world(world):
    seed, flip = world
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    assert trial.dt == .002
    x, targets = alternating_pair()
    lift, plant = ("right", "left") if flip else ("left", "right")
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    b = trial.b
    touch = SupportTouch(b.model)
    pelvis = b.model.body("pelvis").id
    knees = [b.joints[s+"_knee"] for s in (plant, lift)]
    scale = np.array([1000., 1000. if flip else -1000.])
    rows = []

    def ease(t, i):
        return .2 * max(0., min(1., (580-2*i)/220)) if i >= 80 else 0.

    for bias in BIASES:
        prefix, commands = sha256(), sha256()
        pressure, geometry = {}, {}
        targets_log = []

        def adjust(t, i, target):
            local = i - 4000
            if 370 < local < 695:
                target[cols] += wave[local] * change
            commands.update(target.tobytes())
            targets_log.append(target.copy())
            if i <= 2700:
                for values in (b.data.qpos, b.data.qvel, b.data.ctrl):
                    prefix.update(values.tobytes())
                if i >= 2400 and i % 10 == 0:
                    loads = support_groups(touch.read(b.data))
                    pressure[2*i-2] = [loads[s+"_"+k]/t.weight for k in ("rear", "palm")
                                       for s in (lift, plant)]
            # Cached kinematics and touch from the preceding implicitfast tick.
            j = i-1
            if 2000 <= j <= 4200 and (j % 10 == 0 or 2400 <= j <= 2500):
                mid = b.data.xanchor[knees, :2].mean(axis=0)
                points = [b.data.subtree_com[pelvis, :2],
                          b.data.geom_xpos[b.hands[plant], :2],
                          b.data.geom_xpos[b.hands[lift], :2]]
                geometry[j] = [*(mid*scale), *((np.array(points)-mid)*scale).ravel()]

        frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(bias/4,),
                           ease=ease, diagnostic=adjust, third_advance="stiffness")
        if bias == 3:
            neutral, original = frames, np.array(targets_log)
        else:
            changed = np.flatnonzero(np.any(original != targets_log, axis=1))
            assert changed[0] == 2700 and changed[-1] == 3999
            assert np.max(np.abs(original[2700]-targets_log[2700])) < 1e-30
            assert frames[:2701] == neutral[:2701]
            assert prefix.hexdigest() == rows[0]["prefix"]
            assert pressure == rows[0]["pressure"]
        result = score(frames, trial.dt, 3)
        touchdown = result["scores"][1]["touchdown"]
        samples = {}
        for j, values in geometry.items():
            f = frames[j]
            assert abs(values[1]+values[3] - trial.com[1]*scale[1] - f["shift"]*1000) < 1e-8
            if j % 10 == 0 or f["t"] == touchdown:
                samples[2*j] = [round(float(v), 6) for v in values]
        rows.append(dict(seed=seed, flip=flip, bias=bias, targets=commands.hexdigest(),
                         prefix=prefix.hexdigest(), pressure=pressure, geometry=samples, **result))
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
                print(r["seed"], r["flip"], r["bias"], r["through_touchdown"],
                      s["seconds"], s["first_loss"], r["first_violation"], flush=True)


if __name__ == "__main__":
    main()
