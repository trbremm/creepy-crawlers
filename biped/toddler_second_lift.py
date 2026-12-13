"""Two opposite palm lifts in one simulation with uninterrupted physical state."""
import argparse
import json
from pathlib import Path
from toddler_return_reference import REFERENCE, movement
from toddler_weight_shift import Trial, POINTS, summarize


def assess_pair(frames, dt):
    split = round(4/dt)
    first = summarize(frames[:round(3/dt)+1], dt)
    soft = frames[round(3.6/dt):split]
    # Before the hand switch the first palm is the new supporting palm.
    intact = all(min(f["hand"], f["loads"]["left_rear"], f["loads"]["right_rear"]) > .01
                 for f in soft)
    tail = [dict(f, t=round(f["t"]-4,5)) for f in frames[split:]]
    second = summarize(tail[:round(3/dt)+1], dt)
    loaded = sum(min(f["loads"].values()) > .01 for f in tail if f["t"] >= 5.7)
    fraction = loaded / sum(f["t"] >= 5.7 for f in tail)
    violation = next((f["t"] for f in frames if f["extra"] or f["tilt"]>.45 or f["drop"]>.08), None)
    passed = (first["freed"] and first["recovered"] and intact and second["freed"]
              and second["recovered"] and fraction >= .8 and violation is None)
    return dict(first=first, second=second, soft_intact=intact, final_loaded=fraction,
                first_violation=violation, passed=passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=10.)
    runs = []
    for bias in (False, True):
        x, targets = movement(planted_bias=bias)
        for seed in (6681,6683,6687):
            for flip in (False, True):
                for alternate in (False, True):
                    frames = trial.run(x, seed, flip, test=True, **targets,
                                       alternate_at=4. if alternate else None)
                    result = assess_pair(frames, trial.dt)
                    if alternate:
                        assert frames[:1801:10] == runs[-1]["frames"][:181]
                        r = result["second"]
                        print(bias,seed,flip,result["soft_intact"], r["seconds"],
                              r["first_loss"],round(r["peak_gap"]*1000,1),
                              result["first_violation"],result["passed"],flush=True)
                    else:
                        result.pop("second")
                        result["passed"] = (result["first"]["freed"] and result["first"]["recovered"]
                                            and result["first_violation"] is None
                                            and result["final_loaded"] >= .8)
                    runs.append(dict(bias=bias, seed=seed, flip=flip, alternate=alternate,
                                     **result, frames=frames[::10]))
    with args.out.open("x") as file:
        json.dump(dict(reference=REFERENCE, points=POINTS, dt=trial.dt, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
