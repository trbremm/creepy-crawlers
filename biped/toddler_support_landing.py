"""Third landing factorial, same 14 s body and reference score as toddler_support."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numpy as np

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_support import score
from toddler_touch import SupportTouch, support_groups

OFFSETS = ((0, 0), (-6, 0), (6, 0), (0, -6), (0, 6))


def contact_history(frames, plant, stop):
    """Intervals inclusive, restricted to the third attempt before violation."""
    history = []
    for f in frames[4000:]:
        if stop is not None and f["t"] >= stop:
            break
        loads = f["loads"]
        state = (loads[plant+"_rear"] > .01, min(loads.values()) > .01)
        if not history or history[-1][2:] != list(state):
            history.append([f["t"], f["t"], *state])
        else:
            history[-1][1] = f["t"]
    return history


def trial_block(task):
    seed, flip, pulse, offsets = task
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    assert trial.dt == .002
    x, targets = alternating_pair()
    touch = SupportTouch(trial.b.model)
    lift, plant = ("right", "left") if flip else ("left", "right")
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    wave = sum(trial.landing)
    rows = []
    for pitch, roll in offsets:
        change = np.deg2rad([pitch, roll])
        readings = []

        def adjust(t, i, target):
            local = i - 4000
            if (pitch or roll) and 370 < local < 695:
                target[cols] += wave[local] * change
            if 0 <= local <= 750 and local % 10 == 0:
                loads = support_groups(touch.read(t.b.data))
                readings.append([round((loads[lift+"_"+k] - loads[plant+"_"+k])/t.weight, 8)
                                 for k in ("rear", "palm")])

        def ease(t, i):
            return .2 * max(0., min(1., (580-2*i)/220)) if i >= 80 else 0.

        frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                           ease=ease if pulse else None, diagnostic=adjust)
        if not (pitch or roll):
            neutral = frames
        else:
            assert frames[:4371] == neutral[:4371]
        result = score(frames, trial.dt, 3)
        s = result["scores"][2]
        loss = s["first_loss"]
        violation = result["first_violation"]
        # A lost patch after qualified clearance does not veto the reference.
        events = []
        if not s["freed"] and loss is not None:
            events.append((round(8 + loss, 5), "support"))
        if violation is not None:
            f = frames[round(violation/trial.dt)]
            events.append((violation, "extra" if f["extra"] else "tilt" if f["tilt"] > .45 else "drop"))
        if not s["recovered"] and s["returned_fraction"] < .8:
            # 151 samples inclusive, at most 30 missing to retain 80%.
            misses = [f["t"] for f in frames[5350:5501] if min(f["loads"].values()) <= .01]
            events.append((misses[30], "recovery"))
        baseline = readings[8]
        trends = {"before": [], "after": []}
        for j, reading in enumerate(readings):
            ms = j*20 - 2
            group = "before" if loss is None or ms < round(loss*1000) else "after"
            trends[group].append([ms, *[round(v-b, 8) for v, b in zip(reading, baseline)]])
        rows.append(dict(seed=seed, flip=flip, pulse=pulse, offset=[pitch, roll],
                         first_exclusion=min(events, default=None), baseline=baseline,
                         trends=trends, contacts=contact_history(frames, plant, violation),
                         **result))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--candidate", nargs=2, type=int)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--pulse-only", action="store_true")
    args = parser.parse_args()
    offsets = OFFSETS if args.candidate is None else (OFFSETS[0], tuple(args.candidate))
    tasks = [(s, f, p, offsets) for s in args.seeds for f in (False, True) for p in ((True,) if args.pulse_only else (False, True))]
    with args.out.open("x") as out, ProcessPoolExecutor(args.workers) as pool:
        for rows in pool.map(trial_block, tasks):
            for r in rows:
                print(json.dumps(r, allow_nan=False), file=out, flush=True)
                print(r["seed"], r["flip"], r["pulse"], r["offset"], r["through_touchdown"],
                      r["scores"][-1]["seconds"], r["first_exclusion"], flush=True)


if __name__ == "__main__":
    main()
