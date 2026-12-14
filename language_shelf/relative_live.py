"""Run folded target messages on the same live simulated body as episode_live."""
import json
from itertools import product
import numpy as np
import torch

from bug import bug
from volumes.calculus import fold, graph, witness
from .relative import model


def reader(swap, visible):
    original, manual = model(True, True, swap, "11", "relative", True, visible)
    reduced = fold(original, "eyes").vertex
    if witness(manual, reduced) is not None:
        raise AssertionError("Wrong target route")
    return original, reduced


@torch.no_grad()
def trial(v, cue, seed, side, fixed=None):
    torch.manual_seed(seed)
    brain = bug.make(2, 4)
    body = bug.M.Millipede(4)
    body.reset(seed)
    body.th = 0.

    def head():
        return body.to_world(body.shape()[0][0] + np.array([bug.M.SEG / 2, 0]))

    goals = head() + np.array([[0, 0], [5, 3*side], [5, -3*side]])
    state, trace = v.start, []
    for t in range(121):
        command = {0: ("stop", "it"), 60: ("resume", cue)}.get(t, ("", ""))
        state, target = v.step(state, (*command, "000"))
        if fixed and target:
            target = fixed
        pose = head()
        eyes = bug.SK.eyes(pose, body.th, goals[[target] if target else []])
        trace.append((pose.tolist(), eyes.tolist()))
        if t < 120:
            body.step(brain.step(eyes, body.a, body.h, body.side, body.sg)[0])
    return trace


def experiment():
    torch.set_num_threads(1)
    results = []
    for swap in (False, True):
        raw, full = reader(swap, True)
        _, bit = reader(swap, False)
        for seed, side in product((11, 29, 47), (-1, 1, 0)):
            paths = [trial(full, cue, seed, side) for cue in ("it", "other")]
            for cue, path in zip(("it", "other"), paths):
                if trial(raw, cue, seed, side) != path:
                    raise AssertionError("Fold drifted")
            # The bit is identical for either cue. Check both constant decoders.
            for fixed, cue in ((1, "it"), (2, "other")):
                if trial(bit, cue, seed, side, fixed) != paths[2-fixed]:
                    raise AssertionError("Wrong fixed route")
            a, b = paths
            split = next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), None)
            distance = float(np.linalg.norm(np.subtract(a[-1][0], b[-1][0])))
            results.append(dict(swap=swap, seed=seed, side=side, split=split, distance=distance,
                                eyes=[x[60][1] for x in paths], same_head=a[60][0] == b[60][0]))
    return dict(activity=len(graph(bit)), targets=len(graph(full)), trials=results)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
