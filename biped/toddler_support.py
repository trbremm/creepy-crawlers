"""Third transfer comparison. Run from repository root with a new output path."""
import argparse
import json
from pathlib import Path

from toddler_pair import Trial, REFERENCE, alternating_pair
from toddler_third_lift import assess_sequence
from toddler_touch import SupportTouch, support_groups


def score(frames, dt, count):
    result = assess_sequence(frames, dt, count)
    result["strict"] = result["passed"] and all(
        s["first_loss"] is None for s in result["scores"])
    for j, s in enumerate(result["scores"]):
        end = s["interval"][1] if s["interval"] else 3.
        start = round((4*j + end)/dt)
        stop = round((4*j + 3)/dt)
        landing = next((f["t"] for f in frames[start:stop+1] if s["interval"] and f["hand"] > .01), None)
        s["touchdown"] = landing
        s["supported_return"] = landing is not None and (
            s["first_loss"] is None or round(4*j + s["first_loss"], 5) > landing)
    result["through_touchdown"] = result["passed"] and all(
        s["supported_return"] for s in result["scores"])
    return result


def sweep(mode):
    if mode == "deadline":
        for onset in (240, 280, 320, 340, 360, 380):
            yield "shift", .06, onset
        return
    yield "pair", 0., 0
    yield "script", 0., 0
    if mode == "shift":
        for amount in (.1, .2, .3, .4):
            yield "shift", amount, 160
    elif mode == "fine":
        for amount in (.02, .04, .06, .08):
            yield "shift", amount, 160
        for amount in (.1, .2):
            yield "pulse", amount, 160
    else:
        yield "pulse", .5, 160
        for onset in (160, 240, 280):
            yield "pulse", 1., onset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--mode", choices=["shift", "pulse", "fine", "deadline"], default="shift")
    args = parser.parse_args()
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14.,
                  touch=args.mode != "shift")
    assert trial.dt == .002
    x, targets = alternating_pair()
    with args.out.open("x") as out:
        for seed in args.seeds:
            for flip in (False, True):
                for kind, amount, onset in sweep(args.mode):
                    pair = kind == "pair"
                    trace = []
                    sensor = SupportTouch(trial.b.model) if args.mode != "shift" else None

                    def ease(t, i):
                        # mj_step left the preceding tick's touch readings here.
                        ms = 2*i
                        if kind == "script" and sensor and ms <= 400:
                            loads = support_groups(sensor.read(t.b.data))
                            trace.append(dict(ms=ms, shift=float(t.shift[i, 0]),
                                              **{k: v/t.weight for k, v in loads.items()}))
                        if ms < onset:
                            return 0.
                        if kind == "pulse":
                            return amount * max(0., min(1., (580-ms)/220))
                        return amount

                    frames = trial.run(x, seed, flip, test=True, **targets,
                                       intermediate_scales=() if pair else (.75,),
                                       ease=None if pair else ease)
                    result = score(frames, trial.dt, 2 if pair else 3)
                    row = dict(seed=seed, flip=flip, kind=kind, action=amount,
                               onset=onset, trace=trace, **result)
                    print(json.dumps(row, allow_nan=False), file=out, flush=True)
                    print(seed, flip, kind, amount, onset, result["passed"], result["strict"],
                          [(s["seconds"], s["first_loss"]) for s in result["scores"]], flush=True)


if __name__ == "__main__":
    main()
