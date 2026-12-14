"""Move the moth. The environment issues one relative instruction on arrival."""
import argparse
import json
import numpy as np
import torch

from bug import bug
from .relative_live import reader


@torch.no_grad()
def run(vertex, seed, x, replay=False, tick=None, sensor=None, side=-3, horizon=260):
    torch.manual_seed(seed)
    brain = bug.make(2, 4)
    body = bug.M.Millipede(4)
    body.reset(seed)
    body.th = 0.

    def head():
        return body.to_world(body.shape()[0][0] + np.array([bug.M.SEG / 2, 0]))

    goals = head() + np.array([[0, 0], [10, 3], [x, side]])
    state = vertex.start
    switch = tick if replay else None
    hit = [None, None]
    nearest = [float("inf"), float("inf")]
    trace = []
    for t in range(horizon):
        op = ("resume", "other") if t == switch else ("", "")
        state, target = vertex.step(state, (*op, "000"))
        pose = head()
        eyes = bug.SK.eyes(pose, body.th, goals[[target]])
        trace.append((pose.tolist(), eyes.tolist()))
        body.step(brain.step(eyes, body.a, body.h, body.side, body.sg)[0])
        distance = float(np.linalg.norm(head()-goals[target]))
        i = 2-target
        nearest[i] = min(nearest[i], distance)
        if not replay and i == 0:
            # At the next boundary the currently selected target is still visible.
            if sensor is None:
                arrived = distance <= 1
            else:
                arrived = sensor(bug.SK.eyes(head(), body.th, goals[[target]]))
            if arrived:
                switch = t+1
        if distance <= 1 and hit[i] is None:
            hit[i] = t+1
    return dict(x=x, switch=switch, hit=hit,
                nearest=[d if np.isfinite(d) else None for d in nearest]), trace


def compare(seed, x):
    _, v = reader(False, True)
    near, _ = run(v, seed, 5)
    live, a = run(v, seed, x)
    fixed, b = run(v, seed, x, True, near["switch"])
    split = next((t for t, (u, w) in enumerate(zip(a, b)) if u != w), None)
    moment = None if split is None else dict(tick=split, same_pose=a[split][0] == b[split][0],
                                             eyes=[a[split][1], b[split][1]])
    return dict(seed=seed, near=near, live=live, fixed=fixed, split=moment)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--x", type=float, default=8, help="forward distance of the moved moth in metres")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    torch.set_num_threads(1)
    seeds = (11, 29, 47) if args.seed is None else (args.seed,)
    print(json.dumps([compare(s, args.x) for s in seeds], indent=2))
