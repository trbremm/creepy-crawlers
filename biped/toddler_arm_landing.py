"""Search a two-stage arm return on development, then compare frozen commands."""
import argparse
import json
from pathlib import Path

import numpy as np
from toddler_landing_state import footprint
from toddler_palm_return import BASELINE, measure
from toddler_weight_shift import NAMES, Trial


def simulate(trial, offsets, landing, seed=101, flip=False, test=False):
    samples = []
    def observe(t, tick, target):
        if tick in (0, round(1.40/t.dt)):
            samples.append(footprint(t, flip)["moving_hand"])
    frames = trial.run(offsets, seed, flip, test=test, full=True, landing=landing,
                       diagnostic=observe)
    delta = np.subtract(samples[1], samples[0])
    result = measure(frames, trial.dt if test else trial.dt*10)
    result.update(delta_mm=delta.tolist(), error_mm=float(np.linalg.norm(delta)))
    return result, frames


def objective(result, frames):
    tail = frames[60:]  # Development samples every 20 ms, starting here at 1.20 s.
    penalty = np.mean([
        12*np.hypot(f["shift"], f["back"]) + 2*f["tilt"] + 5*bool(f["extra"])
        + 6*max(0, .12-min(f["loads"].values())) for f in tail])
    return float(penalty + .012*result["error_mm"] + 30*max(0, .20-result["seconds"])
                 + 2*(1-result["returned_fraction"]) + 3*(not result["recovered"]))


def search(trial, offsets, path):
    rng = np.random.default_rng(6330)
    mean = [-30, 7, -10, -12, 6, 0]
    sd = np.array([20, 12, 24, 20, 14, 22])
    history = []
    with path.open("x") as file:
        for generation in range(10):
            candidates = np.clip(rng.normal(mean, sd, (20, 6)), [-65,-15,-44]*2, [45,55,70]*2)
            for x in candidates:
                result, frames = simulate(trial, offsets, x)
                cost = objective(result, frames)
                history.append((cost, x))
                print(json.dumps(dict(generation=generation, cost=cost, landing=x.tolist(),
                                      **result)), file=file, flush=True)
            history.sort(key=lambda pair: pair[0])
            elite = np.array([x for _, x in history[:6]])
            mean = elite.mean(0)
            sd = np.maximum(2., elite.std(0)*1.15)
            print(generation, history[0][0], history[0][1].round(2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(return_advance=.12)
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    if not args.search.exists():
        search(trial, offsets, args.search)
    with args.search.open() as file:
        best = min(map(json.loads, file), key=lambda row: row["cost"])
    selected = np.array(best["landing"])
    runs = []
    for name, x in (("early", np.zeros(6)), ("shoulder", selected*[1,1,0,1,1,0]),
                    ("combined", selected)):
        for seed in (6331, 6333, 6337):
            for flip in (False, True):
                result, frames = simulate(trial, offsets, x, seed, flip, True)
                if name != "early":
                    assert frames[:371:10] == runs[len(runs)%6]["frames"][:38]
                runs.append(dict(mode=name, seed=seed, flip=flip, landing=x.tolist(),
                                 **result, frames=frames[::10]))
                if not flip:
                    print(name, seed, result["seconds"], round(result["error_mm"], 2),
                          result["first_extra"], result["recovered"])
    with args.out.open("x") as file:
        json.dump(dict(points=baseline["points"], dt=trial.dt, selected=best, runs=runs),
                  file, allow_nan=False)


if __name__ == "__main__":
    main()
