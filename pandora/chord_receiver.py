"""School and test an isolated receiver. Only raw midpoint arrows cross the seam."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from mendel import chorus
from pandora.ring_fixture import strip, warm, WINDOW, sweep
from volumes.chord_receiver import Receiver

ARMS = ("live", "cut_A", "cut_B", "cut_C", "shuffle_A", "shuffle_B", "shuffle_C")


def cases(test):
    delays, labels = sweep()
    select = (delays[:, 1]-delays[:, 0]) % 2 == int(test)
    # Both starts occur for every timing pattern. Complement the middle start.
    starts = np.array([[0, 1, 0], [1, 0, 1]]) + 2*int(test)
    index = np.concatenate([delays[select]+16*s for s in starts])
    return torch.as_tensor(index), torch.Tensor(np.tile(labels[select], 2))


class Sources:
    """One live sender and 64 local histories per region, shared by exact fan-out."""
    def __init__(self, seed):
        self.rings = [strip(7, seed+1000*i, 1.) for i in range(4)]
        self.h = [warm(r, 7) for r in self.rings]
        self.h[0] = self.h[0][:1]
        for i in range(1, 4):
            self.h[i] = self.h[i].repeat_interleave(16, 0)
        line = []
        for t in range(WINDOW+15):
            h, ring = self.h[0], self.rings[0]
            arrow = ring.arrows(h)[:, -1:]
            self.h[0], _ = ring.step(h, arrow)
            line = [arrow]+line[:15]
            if t >= 15:
                self.tick(torch.cat(line).repeat(4, 1, 1))
        for _ in range(32):
            self.tick()

    def tick(self, write=None):
        mid = []
        for i in range(1, 4):
            ring, h = self.rings[i], self.h[i]
            field = ring.arrows(h)[:, -1:]
            if write is not None:
                field = field + .25*write
            self.h[i], out = ring.step(h, field)
            mid.append(out[:, 4, 0])
        return torch.stack(mid, 1)


def collect(mid, index):
    return mid[index, torch.arange(3)]


def fit(states, y):
    # A leaky linear terminal is equivalent to fitting the same synapses on
    # filtered site activity. Only the school has labels and target windows.
    x = torch.zeros(len(y), states[0].shape[1]+1)
    rows = []
    for t, state in enumerate(states):
        x[:, :-1] += .08*(state-x[:, :-1])
        x[:, -1] += .08*(1-x[:, -1])
        if t >= 32:
            rows.append(x.clone())
    X = torch.cat(rows).double()
    gram = X.T @ X
    gram.diagonal().add_(1e-5*gram.trace()/len(gram))
    return torch.linalg.solve(gram, X.T @ y.double().repeat(len(rows))).float()


def school(seed, board):
    index, y = cases(False)
    source = Sources(seed)
    region = Receiver(board, len(index))
    states, inputs = [], []
    for _ in range(96):
        incoming = collect(source.tick(), index)
        inputs.append(region.wire[0].clone())
        region.step(incoming)
        states.append(region.x)
    return fit(states, y), fit(inputs, y)


def correct(x, y):
    return float((.5+.5*torch.sign(x)*y).mean())


def evaluate(seed, board, weights, linear):
    index, y = cases(True)
    n = len(index)
    source = Sources(seed)
    region = Receiver(board, n*len(ARMS), weights=weights)
    longer = Receiver(board, n, delay=11, weights=weights)
    rng = np.random.default_rng([seed, 608])
    permutations = [torch.as_tensor(rng.permutation(n)) for _ in range(3)]
    outputs, delayed, direct = [], [], []
    base = torch.zeros(n)
    for t in range(104):
        arrows = collect(source.tick(), index)
        longer.step(arrows)
        delayed.append(longer.output.clone())
        if t >= 96:
            continue
        batch = arrows.repeat(len(ARMS), 1, 1)
        for j in range(3):
            batch[1+j, :, j] = 0
            batch[4+j, :, j] = arrows[permutations[j], j]
        current = region.wire[0, :n] @ linear[:-1] + linear[-1]
        base += .08*(current-base)
        direct.append(base.clone())
        region.step(batch.flatten(0, 1))
        if t == 47:
            clone = Receiver(board, len(region.x), weights=weights)
            clone.restore(region.checkpoint())
        elif t > 47:
            clone.step(batch.flatten(0, 1))
            if not torch.equal(clone.output, region.output):
                raise AssertionError("restart drift")
        outputs.append(region.output.reshape(len(ARMS), n).clone())
    scores = torch.stack(outputs)[32:].transpose(0, 1)
    rows = {name: correct(x, y) for name, x in zip(ARMS, scores)}
    rows["linear"] = correct(torch.stack(direct)[32:], y)
    rows["longer"] = correct(torch.stack(delayed)[40:], y)
    # Class twins have the same first two contacts and differ only in C.
    assert torch.equal(index[::2, :2], index[1::2, :2])
    assert torch.all(abs(index[::2, 2]-index[1::2, 2]) == 8)
    rows["both_correct"] = float(((scores[0, :, ::2] > 0) & (scores[0, :, 1::2] < 0)).float().mean())
    return rows


@torch.no_grad()
def trial(seed, out):
    card = chorus.write(points=192, seed=seed, arms=["fixed"], fixed_gains=(.85,))
    board = chorus.grow(card)
    w, linear = school(seed, board)
    file = out/f"receiver-{seed}.npz"
    np.savez(file, weights=w.numpy(), linear=linear.numpy())
    with np.load(file) as saved:
        scores = evaluate(seed, board, torch.Tensor(saved["weights"]), torch.Tensor(saved["linear"]))
    print(seed, scores, flush=True)
    return dict(seed=seed, scores=scores, restart=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seeds", nargs="+", type=int, default=list(range(171, 177)))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(1)
    rows = [trial(seed, args.out) for seed in args.seeds]
    (args.out/"recognition.json").write_text(json.dumps(rows, indent=2)+"\n", encoding="utf8")
