"""Pass one pre-token activation between tiny attention models on CPU.

python agent_shelf/tensor_play/join.py ant left moth up ant
python agent_shelf/tensor_play/join.py --train --out runs/another
"""
import argparse
import itertools
import json
import math
from pathlib import Path

import torch
from torch import nn

ROOT = Path(__file__).resolve().parent
DEFAULT = ROOT / "runs" / "first"
ANIMALS = ("bee", "fly", "cat", "bat", "ant", "moth")
DIRS = ("left", "right", "up", "down")
WIDTH, STEPS, BATCH = 16, 300, 64
SEEDS = (1, 2, 3)
torch.set_num_threads(1)


def cases(heldout):
    rows = []
    for a, b in itertools.permutations(range(len(ANIMALS)), 2):
        if (min(a, b) >= len(ANIMALS) - 2) != heldout:
            continue
        for u, v in itertools.product(range(len(DIRS)), repeat=2):
            rows.extend([[a, u, b, v, a, u], [a, u, b, v, b, v]])
    data = torch.tensor(rows)
    return data[:, :5], data[:, 5]


def noise(n, points, seed=None):
    rng = None if seed is None else torch.Generator().manual_seed(seed)
    return .05 * torch.randn(n, 2, points, WIDTH, generator=rng)


class Tiny(nn.Module):
    def __init__(self):
        super().__init__()
        self.names = nn.Embedding(len(ANIMALS), WIDTH)
        self.directions = nn.Embedding(len(DIRS), WIDTH)
        self.query = nn.Linear(WIDTH, WIDTH)
        self.key = nn.Linear(WIDTH, WIDTH)
        self.value = nn.Linear(WIDTH, WIDTH)
        self.decode = nn.Linear(WIDTH, len(DIRS))

    def encode(self, x, jitter):
        # Grammar supplies two slots. Each direction borrows the preceding name.
        # Within each slot the points are noisy samples in embedding space.
        keys = self.key(self.names(x[:, [0, 2]])[:, :, None] + jitter)
        values = self.value(self.directions(x[:, [1, 3]])[:, :, None] + jitter)
        q = self.query(self.names(x[:, 4]))[:, None, None]
        scores = (keys * q).sum(-1) / math.sqrt(WIDTH)
        weights = scores.flatten(1).softmax(-1)
        return (weights[:, :, None] * values.flatten(1, 2)).sum(1)


def train(seed, x, y):
    torch.manual_seed(seed)
    model = Tiny()
    opt = torch.optim.Adam(model.parameters(), lr=.015)
    for _ in range(STEPS):
        i = torch.randint(len(x), (BATCH,))
        points = torch.randint(1, 7, ()).item()
        h = model.encode(x[i], noise(BATCH, points))
        loss = nn.functional.cross_entropy(model.decode(h), y[i])
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model.eval().requires_grad_(False)


def load_models(folder=DEFAULT):
    models = {}
    for seed in SEEDS:
        model = Tiny()
        model.load_state_dict(torch.load(folder / f"seed{seed}.pt", weights_only=True))
        models[seed] = model.eval().requires_grad_(False)
    return models


def align(a, b):
    # Orthogonal Procrustes on paired training states only. No decoder or label.
    ma, mb = a.mean(0), b.mean(0)
    u, _, vh = torch.linalg.svd((a - ma).T @ (b - mb))
    return ma, u @ vh, mb


def read(src, dst, h, bridge):
    ma, rotation, mb = bridge
    return {"own": src.decode(h), "zero": dst.decode(torch.zeros_like(h)),
            "direct": dst.decode(h), "aligned": dst.decode((h - ma) @ rotation + mb)}


def experiment(folder):
    folder.mkdir(parents=True, exist_ok=False)
    x, y = cases(False)
    for seed in SEEDS:
        torch.save(train(seed, x, y).state_dict(), folder / f"seed{seed}.pt")
    models = load_models(folder)
    calibration = {s: m.encode(x, noise(len(x), 2, 100 + s)) for s, m in models.items()}
    bridges = {s: align(calibration[s], calibration[s % 3 + 1]) for s in SEEDS}
    torch.save(bridges, folder / "alignments.pt")
    test, target = cases(True)
    summary = dict(torch=torch.__version__, steps=STEPS, batch=BATCH, train=len(x),
                   test=len(test), animals=ANIMALS, directions=DIRS, rows=[])
    for p in (1, 2, 4, 6):
        jitter = noise(len(test), p, 200 + p)
        for s, src in models.items():
            dest = s % 3 + 1
            logits = read(src, models[dest], src.encode(test, jitter), bridges[s])
            correct = {k: (v.argmax(-1) == target).sum().item() for k, v in logits.items()}
            row = dict(source=s, destination=dest, points=p, correct=correct)
            print(row)
            summary["rows"].append(row)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--out", type=Path, default=DEFAULT)
    parser.add_argument("--seed", type=int, choices=SEEDS, default=1)
    parser.add_argument("--points", type=int, choices=range(1, 7), default=2)
    parser.add_argument("words", nargs="*", default="ant left moth up ant".split())
    args = parser.parse_args()
    folder = ROOT / args.out
    if args.train:
        experiment(folder)
        return
    if len(args.words) != 5:
        parser.error("Use five tokens, e.g. ant left moth up ant")
    a, u, b, v, q = args.words
    if a == b or q not in (a, b) or {a, b} - set(ANIMALS) or {u, v} - set(DIRS):
        parser.error(f"Use two distinct animals from {ANIMALS}, directions from {DIRS}, then either animal.")
    x = torch.tensor([[ANIMALS.index(a), DIRS.index(u), ANIMALS.index(b),
                       DIRS.index(v), ANIMALS.index(q)]])
    p, s = args.points, args.seed
    test, _ = cases(True)
    idx = (test == x).all(1).nonzero().flatten()
    jitter = noise(len(test), p, 200 + p)[idx] if len(idx) else noise(1, p, 300 + p)
    models = load_models(folder)
    bridge = torch.load(folder / "alignments.pt", weights_only=True)[s]
    h = models[s].encode(x, jitter)
    print(" ".join(args.words), f"...  {s} -> {s % 3 + 1}")
    print("state", [round(n, 3) for n in h[0].tolist()])
    for name, logits in read(models[s], models[s % 3 + 1], h, bridge).items():
        print(f"{name:8} {DIRS[logits.argmax().item()]:6} {logits.softmax(-1).max():.1%}")


if __name__ == "__main__":
    main()
