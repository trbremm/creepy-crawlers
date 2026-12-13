"""Matched live trials of return timing after the toddler's supported lift."""
import argparse
import json
from pathlib import Path

from toddler_weight_shift import NAMES, Trial, summarize


BASELINE = Path(__file__).parent / "results" / "toddler_weight_shift.json"


def measure(frames, dt):
    result = summarize(frames, dt)
    # A loaded contact after lift, even if another support was already lost.
    first_clear = next((f["t"] for f in frames if f["gap"] >= .003), None)
    touchdown = next((f["t"] for f in frames if first_clear is not None
                      and f["t"] > first_clear and f["hand"] > .01), None)
    result.update(touchdown=touchdown, forward_120_m=-frames[round(1.2 / dt)]["back"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    runs = []
    for advance in (0., .12):
        trial = Trial(return_advance=advance)
        for seed in (6191, 6193, 6197):
            for flip in (False, True):
                frames = trial.run(offsets, seed, flip, test=True)
                run = dict(seed=seed, side="right" if flip else "left", advance=advance,
                           **measure(frames, trial.dt))
                runs.append(dict(**run, frames=frames[::10]))
                print(seed, run["side"], advance, run["seconds"], run["touchdown"],
                      round(run["forward_120_m"] * 1000, 2), run["first_loss"],
                      run["first_extra"], run["recovered"])
    with args.out.open("x") as file:
        json.dump(dict(degrees=baseline["degrees"], points=baseline["points"],
                       dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
