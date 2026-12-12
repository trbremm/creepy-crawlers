"""Closed-loop phase experiment. Run in a fresh process. Only active leaves can hear."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from moire_router import HERE, Router, layout, fields, tick
from beat_counter import new_counter


def fixture(seed, placement):
    weights = json.loads((HERE / "results/router_mixed_reach_20261211.json").read_text())["weights"]
    model = Router()
    model.load_state_dict({k: torch.tensor(v) for k, v in weights[f"hyp:{seed}"].items()})
    model.radius.fill_(.8)
    _, distances = layout(7, "hyp", 2, placement, .5, False, 25)
    return model, model.links(distances, 2)


def scene(t, targets):
    if t == 0:
        return np.zeros_like(targets)
    if 8 <= t < 152 or 155 <= t < 168:
        return targets
    if t >= 180:
        return (targets+53) % 128
    return np.full_like(targets, -1)


@torch.no_grad()
def trial(seed, placement, arm, threshold, targets, override=None):
    model, links = fixture(seed, placement)
    size = len(targets)
    count = new_counter(seed, size)
    # Precompute socket intensities for each possible launched phase. This
    # table contains no target or predictions. Active leaves come from tick().
    waves = torch.cat((fields(7, "pair"), torch.zeros(1, 127, 2)))
    phases = torch.zeros(size, dtype=torch.long)
    pipeline = torch.full((size, 7), 128, dtype=torch.long)
    levels = torch.arange(1, 128).log2().long()
    h = torch.zeros(size, 255)
    h[:, 0] = 1
    trace = []
    for t in range(316):
        for _ in range(1 if arm == "fast" else 7):
            pipeline = pipeline.roll(1, 1)
            pipeline[:, 0] = phases
            gates = waves[pipeline[:, levels], torch.arange(127)]
            h = tick(model, h, gates, links)
        active = h[:, -128:] > .5
        leaf = np.where(active.sum(1).numpy() == 1, h[:, -128:].argmax(1).numpy(), -1)
        cue = scene(t, targets)
        heard = (cue >= 0) & (leaf == cue) if override is None else override[t]
        count.tick(heard, np.ones(size, bool))
        value = count.level()
        if arm == "instant":
            value = heard.astype(float)
        if arm == "scan":
            value = np.zeros(size)
        moving = value < threshold
        trace.append((phases.numpy(), leaf, heard, value, moving))
        phases = (phases + torch.from_numpy(moving).long()) % 128
    return tuple(np.stack(x) for x in zip(*trace))


def metrics(trace, targets):
    phase, leaf, heard, level, moving = trace
    stay = leaf == targets
    tests = dict(glint=moving[1:5].any(0), acquired=stay[8:136].any(0),
                 hold=stay[144:152].all(0), blackout=stay[152:156].all(0),
                 return_hold=stay[160:168].all(0), release=moving[168:180].any(0),
                 new_hit=(leaf[180:308] == ((targets+53)%128)).any(0),
                 new_hold=(leaf[308:] == ((targets+53)%128)).all(0))
    tests["all_pass"] = np.logical_and.reduce(list(tests.values()))
    # Also require observed departure, rather than only a change in speed.
    tests["glint_exit"] = (leaf[1:5] > 0).any(0) & heard[0]
    tests["depart"] = ((leaf[168:180] >= 0) & ~stay[168:180]).any(0) & stay[167]
    tests["strict"] = tests["all_pass"] & tests["glint_exit"] & tests["depart"] & heard[155]
    return {key: int(v.sum()) for key,v in tests.items()}


def run(threshold, start, arms):
    targets = np.arange(128)
    results = []
    for seed in range(1, 4):
        for arm in arms:
            p = start+seed
            trace = trial(seed, p, arm, threshold, targets)
            row = dict(seed=seed, placement=p, arm=arm, threshold=threshold, **metrics(trace, targets))
            print(row, flush=True)
            row["sample12"] = [col[:, 12].tolist() for col in trace]
            if arm == "counter":
                replay = trial(seed, p, arm, threshold, targets[:1]+77, trace[2][:, 12:13])
                assert all(np.array_equal(trace[i][:,12], replay[i][:,0]) for i in [0,1,2,4])
            results.append(row)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--threshold", type=float, default=.03)
    parser.add_argument("--start", type=int, default=5400)
    parser.add_argument("--arms", nargs="+", default=["counter", "instant", "scan", "fast"])
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = run(args.threshold, args.start, args.arms)
    with args.out.open("x") as f:
        json.dump(rows, f, separators=(",",":"))
