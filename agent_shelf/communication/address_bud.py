"""Frozen shelf transformer for the anonymous reply port. No X/Y identities at inference."""

import argparse
import json
from itertools import product
from pathlib import Path

import torch
from torch.nn import functional as F

from agent_shelf.sprout.sprout import GENOME, Bud

from .blind import cases
from .growth import emit

SEEDS = (11, 29, 47)
STEPS = 1400
GENE = dict(GENOME, fire=5)


def tokens(values, target, reverse):
    # Reuse Bud's vocabulary indices as discrete symbols, without numeric distance.
    first, second = "BA" if reverse else "AB"
    return [
        10 + int(reverse),
        int(values[first]),
        11 - int(reverse),
        int(values[second]),
        int(target),
    ]


def dataset(reserved):
    train, test = [], []
    for a, b, y, r in product(range(1, 10), range(1, 10), range(1, 10), range(2)):
        record = tokens({"A": a, "B": b}, y, r)
        label = 0 if a == y != b else 1 if b == y != a else 2
        (test if tuple(sorted((a, b))) in reserved else train).append(record + [label])
    return torch.tensor(train), torch.tensor(test)


def fit(data, seed):
    torch.manual_seed(seed)
    bud = Bud(GENE)
    opt = torch.optim.AdamW(bud.parameters(), lr=0.004)
    weights = torch.tensor([1.0, 1.0, 0.15])
    for _ in range(STEPS):
        batch = data[torch.randint(len(data), (64,))]
        logits = bud(batch[:, :5])[:, -1, :3]
        loss = F.cross_entropy(logits, batch[:, 5], weight=weights)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return bud.eval().requires_grad_(False)


def predict(model, rows):
    x = torch.tensor([tokens(r["values"], r["target"], r["reverse"]) for r in rows])
    return ["AB?"[i] for i in model(x)[:, -1, :3].argmax(1).tolist()]


def run(source, out):
    torch.set_num_threads(1)
    out.mkdir(parents=True, exist_ok=False)
    reads = json.loads((source / "training.json").read_text())["reads"]
    reserved = {(2, 4), (5, 6)} | {tuple(sorted(map(int, p))) for p in zip(*reads)}
    train, test = dataset(reserved)
    rows = list(cases(reads))
    emit(
        out / "protocol.json",
        dict(reserved=sorted(reserved), steps=STEPS, seeds=SEEDS, train=len(train), test=len(test)),
    )
    for seed in SEEDS:
        model = fit(train, seed)
        path = out / f"bud-{seed}.pt"
        torch.save(model.state_dict(), path)
        frozen = Bud(GENE)
        frozen.load_state_dict(torch.load(path, weights_only=True))
        frozen.eval().requires_grad_(False)
        choices = predict(frozen, rows)
        stats = []
        for data in (train, test):
            guessed = frozen(data[:, :5])[:, -1, :3].argmax(1)
            stats.append(
                dict(
                    total=len(data),
                    correct=int((guessed == data[:, 5]).sum()),
                    confusion=torch.bincount(3 * data[:, 5] + guessed, minlength=9)
                    .reshape(3, 3)
                    .tolist(),
                )
            )
        emit(out / f"decisions-{seed}.json", dict(choices=choices, stats=stats))
        print(seed, stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--out", type=Path, required=True)
    opt = p.parse_args()
    run(opt.source, opt.out)
