"""Compare a third lift from two different second landing commands."""
import argparse
import json
from pathlib import Path
from toddler_return_reference import REFERENCE, alternating_pair
from toddler_weight_shift import Trial, POINTS, summarize


def assess_sequence(frames, dt, attempts):
    scores = []
    for i in range(attempts):
        start = round(4*i/dt)
        window = frames[start:start+round(3/dt)+1]
        local = [dict(f, t=round(f["t"]-4*i,5)) for f in window]
        result = summarize(local, dt)
        soft = frames[max(0,start-round(.4/dt)):start]
        result["intact"] = all(min(f["hand"], f["loads"]["left_rear"],
                                   f["loads"]["right_rear"]) > .01 for f in soft)
        first = result["first_loss"]
        if first is not None:
            result["loss_loads"] = local[round(first/dt)]["loads"]
        scores.append(result)
    violation = next((f["t"] for f in frames if f["extra"] or f["tilt"]>.45 or f["drop"]>.08), None)
    tail = frames[-round(.3/dt)-1:]
    fraction = sum(min(f["loads"].values())>.01 for f in tail)/len(tail)
    passed = (all(s["freed"] and s["recovered"] and s["intact"] for s in scores)
              and violation is None and fraction >= .8)
    return dict(scores=scores, first_violation=violation, final_loaded=fraction, passed=passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14.)
    x, targets = alternating_pair()
    runs = []
    for seed in (6741,6743,6747):
        for flip in (False,True):
            for scales in ((), (1.,), (.75,)):
                frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=scales)
                result = assess_sequence(frames, trial.dt, 2+len(scales))
                if not scales:
                    control = frames[::10]
                else:
                    count = 381 if scales == (1.,) else 271
                    assert frames[:count*10:10] == control[:count]
                runs.append(dict(seed=seed, flip=flip, scales=scales, **result,
                                 frames=frames[::10]))
                print(seed,flip,scales,result["passed"],result["first_violation"],
                      [(s["seconds"],s["first_loss"],s["intact"],round(1000*s["peak_gap"]))
                       for s in result["scores"]],flush=True)
    with args.out.open("x") as file:
        json.dump(dict(reference=REFERENCE, points=POINTS, dt=trial.dt, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
