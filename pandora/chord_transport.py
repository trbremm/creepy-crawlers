"""Transplant frozen receiver behind three independently sampled open strips."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from library import fieldpart
from mendel import chorus
from pandora.ring_fixture import PART
from pandora.chord_receiver import Sources, cases, collect, correct
from volumes.chord_receiver import Receiver


class Valve:
    def __init__(self, seed):
        part = fieldpart.load(PART)
        self.chain = fieldpart.CloudStrip([None]+[part]*3, 1., np.random.default_rng(seed),
                                          sigma=.05, loop=False)
        self.h = self.chain.zeros(65)

    def step(self, values):
        # The last trial is continuously disconnected at the entry field.
        field = torch.zeros(65, 1, 2)
        field[:64, 0, 0] = values
        self.h, out = self.chain.step(self.h, field)
        return out[:, -1, 0]


@torch.no_grad()
def transfer(job):
    torch.set_num_threads(1)
    seed, folder = job
    board = chorus.grow(chorus.write(points=192, seed=seed, arms=["fixed"], fixed_gains=(.85,)))
    with np.load(folder/f"receiver-{seed}.npz") as saved:
        weights = torch.Tensor(saved["weights"])
    source = Sources(seed)
    valves = [Valve(seed+i*1000) for i in (4, 5, 6)]
    index, y = cases(True)
    # First two blocks repeat the held-out comparison. Six more cross all starts.
    other = [s for s in product((2, 3), repeat=3) if s not in ((2, 3, 2), (3, 2, 3))]
    extra = torch.cat([index[:256]%16+16*torch.tensor(s) for s in other])
    paths = [index]
    for j in range(3):
        cut = index.clone()
        cut[:, j] = 64
        paths.append(cut)
    all_paths = torch.cat(paths+[extra])
    region = Receiver(board, len(all_paths), delay=1, weights=weights)
    timed = Receiver(board, 2*len(index), delay=1, weights=weights)
    history = torch.zeros(16, 65)
    offsets = []
    results = []
    for t in range(96):
        x = source.tick()
        arrivals = torch.stack([v.step(x[:, i]) for i, v in enumerate(valves)], 1)
        region.step(collect(arrivals, all_paths))
        delayed = torch.cat([collect(arrivals, index)]*2)
        delayed[:len(index), 2] = history[-8, index[:, 2]]
        delayed[len(index):, 2] = history[0, index[:, 2]]
        history = history.roll(-1, 0)
        history[-1] = arrivals[:, 2]
        timed.step(delayed)
        if t >= 48:
            offsets.append(timed.output.clone())
        if t >= 32:
            results.append(region.output.clone())
    out = torch.stack(results)
    live, a, b, c, rest = out.split([len(y)]*4+[len(extra)], dim=1)
    scores = {k: correct(v, y) for k, v in zip(("live","cut_A","cut_B","cut_C"), (live,a,b,c))}
    scores["other_starts"] = correct(rest, y.repeat(3))
    half, full = torch.stack(offsets).chunk(2, dim=1)
    scores.update(same_window=correct(live[16:], y), delay8=correct(half, y),
                  delay16=correct(full, y))
    scores["both_correct"] = float(((live[:, ::2] > 0) & (live[:, 1::2] < 0)).float().mean())
    print(seed, scores, flush=True)
    return dict(seed=seed, scores=scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    runs = json.loads((args.folder/"recognition.json").read_text(encoding="utf8"))
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(transfer, [(r["seed"], args.folder) for r in runs]))
    (args.folder/"transport.json").write_text(json.dumps(rows, indent=2)+"\n", encoding="utf8")
