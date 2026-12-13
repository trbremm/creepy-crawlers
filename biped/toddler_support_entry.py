"""Compare identical third-entry shoulder commands either side of the changeover."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_support import score
from toddler_touch import SupportTouch, support_groups

CLOCKS = (7840, 8000)


def run_world(task):
    seed, flip, clocks = task
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    assert trial.dt == .002
    x, targets = alternating_pair()
    lift, plant = ("right", "left") if flip else ("left", "right")
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    bump = np.deg2rad(3.) * np.sin(np.pi * np.arange(81)/80)**2
    touch = SupportTouch(trial.b.model)
    rows = []

    def ease(t, i):
        return .2 * max(0., min(1., (580-2*i)/220)) if i >= 80 else 0.

    for onset in (None, *clocks):
        readings = {}
        state = sha256()
        prefixes = {}
        commands = sha256()

        def adjust(t, i, target):
            local = i - 4000
            if 370 < local < 695:
                target[cols] += wave[local] * change
            if onset is not None and 0 < i-onset//2 < 80:
                target[cols[1]] += bump[i-onset//2]
            commands.update(target.tobytes())
            if i <= 4080:
                for values in (t.b.data.qpos, t.b.data.qvel, t.b.data.ctrl):
                    state.update(values.tobytes())
                if 2*i in clocks:
                    prefixes[2*i] = state.hexdigest()
            if 3800 <= i <= 4240 and i % 10 == 0:
                loads = support_groups(touch.read(t.b.data))
                readings[2*i] = [(loads[lift+"_"+k] - loads[plant+"_"+k])/t.weight
                                 for k in ("rear", "palm")]

        frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                           ease=ease, diagnostic=adjust, third_advance="stiffness")
        if onset is None:
            neutral = frames
        else:
            assert frames[:onset//2+1] == neutral[:onset//2+1]
            assert prefixes[onset] == rows[0]["prefixes"][onset]
            assert all(v == rows[0]["pressure"][k] for k, v in readings.items() if k <= onset)
        result = score(frames, trial.dt, 3)
        trace = [[f[k] for k in ("t", "shift", "back", "tilt", "support")]
                 for f in frames[3800:4241:10]]
        # Diagnostics only. Never restart official scoring after a support loss.
        entry = frames[4000:4240]
        losses = [f["t"] for f in entry if f["support"] <= .01]
        start = None
        longest = 0
        for i, f in enumerate(frames[4000:4701]):
            if (f["support"] > .01 and f["gap"] >= .003 and f["hand"] <= .01
                    and not f["extra"] and f["tilt"] <= .45 and f["drop"] <= .08):
                if start is None:
                    start = i
                longest = max(longest, 2*(i-start))
            else:
                start = None
        rows.append(dict(entry_losses=losses, diagnostic_ms=longest, seed=seed, flip=flip, onset=onset, targets=commands.hexdigest(),
                         prefixes=prefixes, pressure=readings, trace=trace, **result))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--clocks", nargs="+", type=int, default=CLOCKS,
                        choices=range(7840, 8161, 20))
    args = parser.parse_args()
    worlds = [(seed, flip, args.clocks) for seed in args.seeds for flip in (False, True)]
    with args.out.open("x") as out, ProcessPoolExecutor(args.workers) as pool:
        for rows in pool.map(run_world, worlds):
            for r in rows:
                print(json.dumps(r, allow_nan=False), file=out, flush=True)
                s = r["scores"][-1]
                print(r["seed"], r["flip"], r["onset"], r["through_touchdown"],
                      s["seconds"], s["first_loss"], r["first_violation"], flush=True)


if __name__ == "__main__":
    main()
