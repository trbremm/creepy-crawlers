"""Change only the first planted shoulder offset in an alternating lift."""
import argparse
import json
from pathlib import Path
from toddler_second_lift import assess_pair
from toddler_return_reference import REFERENCE, movement
from toddler_weight_shift import Trial, POINTS


def test_pair(trial, scale, seed, flip, save=False):
    x, targets = movement()
    frames = trial.run(x, seed, flip, test=True, alternate_at=4.,
                       first_bias_scale=scale, **targets)
    dt = trial.dt
    result = assess_pair(frames[:round(10/dt)+1], dt)
    entry = frames[round(4/dt):round(4.84/dt)+1]
    worst = min(entry, key=lambda f: f["support"])
    loaded = frames[-round(.30/dt)-1:]
    fraction = sum(min(f["loads"].values()) > .01 for f in loaded)/len(loaded)
    violation = next((f["t"] for f in frames if f["extra"] or f["tilt"]>.45 or f["drop"]>.08), None)
    held = result["passed"] and fraction >= .8 and violation is None
    row = dict(seed=seed, flip=flip, scale=scale, **result, held=held,
               worst_entry=worst["support"], worst_time=worst["t"],
               last_loaded=fraction, violation=violation, clipped=trial.clipped_ticks)
    if save:
        row["frames"] = frames[::10]
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=10.)
    grid = []
    for scale in (0., .75, .875, 1., 1.125, 1.25):
        rows = [test_pair(trial, scale, seed, False) for seed in (6681,6683,6687)]
        rank = (sum(r["passed"] for r in rows), min(r["worst_entry"] for r in rows), -abs(scale-1))
        print(scale, rank, flush=True)
        grid.append(dict(scale=scale, rank=rank, rows=rows))
    best = max(grid, key=lambda g: g["rank"])["scale"]
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14.)
    runs = []
    for scale in dict.fromkeys((best, 1.)):
        for seed in (6711,6713,6717):
            for flip in (False, True):
                row = test_pair(trial, scale, seed, flip, True)
                runs.append(row)
                print(scale, seed, flip, row["passed"], row["held"], row["worst_entry"],
                      row["second"]["seconds"], row["violation"], flush=True)
    with args.out.open("x") as file:
        json.dump(dict(reference=REFERENCE, points=POINTS, dt=trial.dt, grid=grid,
                       selected=best, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
