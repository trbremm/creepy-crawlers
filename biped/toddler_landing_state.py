"""Diagnostic only: separate residual motion from the landed state."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from toddler_kneel_probe import floor_contacts
from toddler_palm_return import BASELINE
from toddler_weight_shift import NAMES, Trial, summarize


def footprint(trial, flip):
    b = trial.b
    d = b.data
    mujoco.mj_forward(b.model, d)
    groups, extra = floor_contacts(b, trial.groups)
    origin = np.mean([d.body(s+"_shin").xpos[:2] for s in ("left", "right")], axis=0)
    def xy(point):
        return ((point[:2]-origin)*[1000, -1000 if flip else 1000]).tolist()
    result = dict(extra=extra, speed_norm=float(np.linalg.norm(d.qvel)),
                  com=xy(d.subtree_com[b.model.body("pelvis").id]))
    for side in ("left", "right"):
        prefix = "moving" if (side == "right") == flip else "planted"
        result[prefix+"_hand"] = xy(d.body(side+"_hand").xpos)
        for patch in ("palm", "rear"):
            hits = groups[side+"_"+patch]
            result[prefix+"_"+patch] = (xy(np.mean([d.contact[h[0]].pos for h in hits], axis=0))
                                        if hits else None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    offsets = [baseline["degrees"][n] for n in NAMES]
    trial = Trial(return_advance=.12)
    runs = []
    for seed in (6281, 6283, 6287):
        for flip in (False, True):
            for mode in ("quiet", "return", "stop"):
                snapshots = {}
                def observe(t, tick, target):
                    if tick == round(1.40/t.dt):
                        np.testing.assert_array_equal(target, t.start[t.q])
                        snapshots["landed"] = footprint(t, flip)
                        if mode == "stop":
                            t.b.data.qvel[:] = 0
                            t.b.data.qacc_warmstart[:] = 0
                x = np.zeros(len(offsets)) if mode == "quiet" else offsets
                frames = trial.run(x, seed, flip, test=True, diagnostic=observe)
                run = dict(seed=seed, flip=flip, mode=mode, **snapshots,
                           **summarize(frames, trial.dt), frames=frames[::10])
                if mode == "stop":
                    assert run["landed"] == runs[-1]["landed"]
                    assert run["frames"][:70] == runs[-1]["frames"][:70]
                runs.append(run)
                print(seed, flip, mode, run["seconds"], run["recovered"], run["first_extra"],
                      round(-frames[800]["shift"]*1000, 1))
                if seed == 6281 and not flip:
                    print(run["landed"])
    with args.out.open("x") as file:
        json.dump(dict(points=baseline["points"], dt=trial.dt, runs=runs), file, allow_nan=False)


if __name__ == "__main__":
    main()
