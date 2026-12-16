"""Move the returning palm while airborne and measure its landed position."""
import argparse
import json
from pathlib import Path

from toddler_landing_state import footprint
from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    trial = Trial(return_advance=.12)
    runs = []
    for seed in (6301, 6303, 6307):
        for flip in (False, True):
            for pitch in (0, -20, 20):
                snapshots = {}
                def observe(t, tick, target):
                    if tick in (0, round(1.40/t.dt)):
                        snapshots["start" if not tick else "landed"] = footprint(t, flip)
                frames = trial.run(offsets, seed, flip, test=True, diagnostic=observe,
                                   placement_pitch=pitch)
                dx = snapshots["landed"]["moving_hand"][0]-snapshots["start"]["moving_hand"][0]
                run = dict(seed=seed, flip=flip, pitch=pitch, dx_mm=dx, **snapshots,
                           **measure(frames, trial.dt), frames=frames[::10])
                if pitch:
                    assert run["frames"][:38] == runs[-1]["frames"][:38]
                runs.append(run)
                print(seed, flip, pitch, round(dx, 1), run["seconds"], run["touchdown"],
                      run["first_extra"], run["recovered"])
    with args.out.open("x") as file:
        json.dump(dict(points=baseline["points"], dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
