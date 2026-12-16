"""Retest the selected shoulder return past the original scoring window."""
import argparse
import json
from pathlib import Path

import numpy as np
from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    base = json.loads(BASELINE.read_text())
    offsets = [base["degrees"][n] for n in NAMES]
    source = BASELINE.with_name("toddler_arm_landing.json")
    landing = np.array(json.loads(source.read_text())["selected"]["landing"])
    landing[2::3] = 0
    trial = Trial(return_advance=.12, duration=6.)
    runs = []
    for mode, command in (("early", None), ("shoulder", landing)):
        for seed in (6351, 6353, 6357):
            for flip in (False, True):
                frames = trial.run(offsets, seed, flip, test=True, landing=command)
                original = measure(frames[:round(3/trial.dt)+1], trial.dt)
                bad = next((f["t"] for f in frames if f["tilt"] > .45 or
                            f["drop"] > .08 or f["extra"]), None)
                extra = next((f["t"] for f in frames if f["extra"]), None)
                loaded = float(np.mean([min(f["loads"].values()) > .01
                                        for f in frames if f["t"] >= 5.7]))
                stable = original["freed"] and original["recovered"] and bad is None and loaded >= .8
                print(mode, seed, flip, original["recovered"], bad, extra, stable)
                runs.append(dict(mode=mode, seed=seed, flip=flip, original=original,
                                 first_violation=bad, first_extra=extra, final_loaded=loaded,
                                 sustained=stable, frames=frames[::10]))
    with args.out.open("x") as file:
        json.dump(dict(landing=landing.tolist(), points=base["points"], dt=trial.dt,
                       runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
