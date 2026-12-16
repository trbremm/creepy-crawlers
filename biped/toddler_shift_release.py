"""Compare two speeds of releasing the shift after early hand return."""
import argparse
import json
from pathlib import Path

from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    runs = []
    for end in (1.39, 1.81):
        trial = Trial(return_advance=.12, release_end=end)
        for seed in (6221, 6223, 6227):
            for flip in (False, True):
                frames = trial.run(offsets, seed, flip, test=True)
                knee = "left_rear" if flip else "right_rear"
                run = dict(seed=seed, side="right" if flip else "left", release_end=end,
                           opposite_load_140=frames[round(1.4/trial.dt)]["loads"][knee],
                           overshoot_160_m=-frames[round(1.6/trial.dt)]["shift"],
                           **measure(frames, trial.dt))
                print(end, seed, run["side"], run["seconds"], run["first_loss"],
                      round(run["opposite_load_140"], 3), round(run["overshoot_160_m"]*1000, 2),
                      run["first_extra"], run["recovered"])
                runs.append(dict(**run, frames=frames[::10]))
    for a, b in zip(runs[:6], runs[6:]):
        assert a["frames"][:49] == b["frames"][:49]
    with args.out.open("x") as file:
        json.dump(dict(degrees=baseline["degrees"], points=baseline["points"],
                       dt=trial.dt, return_advance=.12, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
