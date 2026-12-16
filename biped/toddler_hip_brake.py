"""Test opposite lateral hip pulses on the live toddler after palm return."""
import argparse
import json
from pathlib import Path
from itertools import groupby

from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def score(frames, dt, flip):
    result = measure(frames, dt)
    i = round(1.34 / dt)
    end = round(1.60 / dt)
    result.update(
        lateral_mm_s=1000*(frames[i-1]["shift"]-frames[i+1]["shift"])/(2*dt),
        overshoot_mm=-1000*frames[end]["shift"],
        forward_mm=-1000*frames[end]["back"])
    for side in ("left", "right"):
        label = "opposite" if (side == "left") == flip else "returning"
        low = [f["loads"][side+"_rear"] <= .01
               for f in frames[:end] if f["t"] >= result["touchdown"]]
        result[label+"_loss_ms"] = round(1000*dt*sum(low))
        result[label+"_longest_ms"] = round(1000*dt*max(
            (len(list(group)) for lost, group in groupby(low) if lost), default=0))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    trial = Trial(return_advance=.12)
    runs = []
    for pulse in (0, -6, 6):
        for seed in (6251, 6253, 6257):
            for flip in (False, True):
                frames = trial.run(offsets, seed, flip, test=True, hip_pulse=pulse)
                run = dict(seed=seed, side="right" if flip else "left", pulse=pulse,
                           **score(frames, trial.dt, flip))
                if pulse:
                    assert frames[:511:10] == runs[len(runs)%6]["frames"][:52]
                runs.append(dict(**run, frames=frames[::10]))
                if not flip:
                    print(pulse, seed, *(round(run[k], 3) if run[k] is not None else None for k in (
                        "seconds", "lateral_mm_s", "overshoot_mm", "forward_mm",
                        "opposite_loss_ms", "opposite_longest_ms", "returning_loss_ms",
                        "first_extra", "recovered")))
    with args.out.open("x") as file:
        json.dump(dict(degrees=baseline["degrees"], points=baseline["points"],
                       dt=trial.dt, return_advance=.12, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
