"""Compare matched scalar and spatial readout scaffolds on held-out event histories."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

import relay_recovery as recovery
from touch_relay import trial, twoway


def walks(part, random_seed, length=10):
    rng = np.random.default_rng(random_seed)
    tape = twoway.Tape(part, length, 1, 0, 32)
    up = torch.zeros(32, dtype=torch.bool)
    for _ in range(length+4):
        tape.step(up, torch.full((32,), -twoway.FULL))
    count = torch.zeros(32)
    values, labels, signs = [], [], []
    for tick in range(64):
        up = up ^ torch.tensor(rng.random(32) < .25)
        state = tape.step(up, torch.where(up, twoway.FULL, -twoway.FULL))
        count = (count + torch.where(up, 1, -1)).clamp(0, length)
        if tick >= 16:
            values.append(state[:,:,0].clone())
            labels.append(count)
            signs.append(up)
    return torch.cat(values), torch.cat(labels), torch.cat(signs)


@torch.no_grad()
def run(seed, examples):
    part = twoway.lib.load(f"twoway_s{seed}")
    training, counts, signs = walks(part, 107)
    test, truth, direction = walks(part, 2313)
    mean = test.mean(1)
    near = (mean[:,None]-mean).abs() <= .02
    aliases = (near & (truth[:,None] != truth) & (direction[:,None] != direction)).any(1)
    interior = (truth>0) & (truth<10)
    metrics, decoders = {}, {}

    def decoder(features):
        def decode(query, return_sign=False):
            distances = torch.cdist(query, features, compute_mode="donot_use_mm_for_euclid_dist")
            indices = distances.topk(5, largest=False).indices
            if return_sign:
                return signs[indices].float().mean(1) > .5
            return counts[indices].mean(1)
        return decode

    for name in ("mean","slices"):
        spatial = name == "slices"
        decode = decoder(training if spatial else training.mean(1,keepdim=True))
        decoders[name] = decode
        x = test if spatial else mean[:,None]
        predicted = decode(x)
        correct = predicted.round() == truth
        metrics[name] = dict(states=len(test), mae=float(abs(predicted-truth).mean()),
                             correct=int(correct.sum()), ambiguous=int(aliases.sum()),
                             ambiguous_correct=int(correct[aliases].sum()), interior=int(interior.sum()),
                             direction_correct=int((decode(x,True)==direction)[interior].sum()))
    touch = trial(seed,examples,lambda x: .2*decoders["mean"](x[:,None]),
                  lambda x: .2*decoders["slices"](x))
    return dict(seed=seed,metrics=metrics,touch=touch)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    torch.set_num_threads(1)
    examples = recovery.holdout(2313)
    data = dict(histories=examples, trials=[run(seed,examples) for seed in (1,2,3)])
    with path.open("x", encoding="utf-8") as file:
        json.dump(data,file,allow_nan=False,separators=(",",":"))
