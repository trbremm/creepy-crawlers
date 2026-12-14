"""python -m transformer_shelf.dialect [--train]"""
import argparse
import json
import random
import time
from itertools import combinations, permutations, product
from pathlib import Path

import torch
from torch import nn

from agent_shelf.sprout.sprout import Bud, GENOME
from volumes.memory_classes import distinguish, refine
from .channel import WORLD, QUESTIONS, answers
from .edit_contract import graph

ROOT = Path(__file__).with_name("dialect139")
SEEDS = (11, 29, 47)
ARMS = ("ordinary", "witness", "contrast")
Q = list(combinations(range(3), 2))
X = torch.tensor(WORLD)
Y = torch.tensor([answers(x)[3:] for x in WORLD])
FLIP = torch.arange(8)[:, None] ^ torch.tensor([4, 2, 1])
EDGES = graph([])
CLASSES = refine(EDGES)
LESSONS = [(i, j, QUESTIONS.index(distinguish(EDGES, x, y)[0])-3)
           for (i, x), (j, y) in combinations(enumerate(WORLD), 2)
           if CLASSES[x] != CLASSES[y]]


def bud(n):
    m = Bud(GENOME)
    m.emit[-1] = nn.Linear(32, n)
    return m


def models(seed):
    torch.manual_seed(seed)
    return nn.ModuleList([bud(4), bud(2), bud(4)])


def writer(m):
    return m[0](X)[:, -1].softmax(-1)


def reader(m, reverse=False):
    prompts = torch.tensor([[s, 4+a, 4+b] for s in range(4)
                            for a, b in ([(b, a) for a, b in Q] if reverse else Q)])
    return m[1](prompts)[:, -1].reshape(4, 3, 2).softmax(-1)


def editor(m):
    return m[2](torch.tensor(list(product(range(4), range(4, 7)))))[:, -1].reshape(4, 3, 4).softmax(-1)


def fit(seed, arm):
    m = models(seed)
    rng = random.Random(seed)
    choose = random.Random(100+seed)
    opt = torch.optim.AdamW(m[:2].parameters(), lr=.006)
    history = {}
    seen = []
    for step in range(160):
        w, r = writer(m), reader(m)
        ids = w.detach().argmax(1).tolist()
        pairs = [(rng.randrange(8), rng.randrange(8), rng.randrange(3)) for _ in range(16)]
        if arm != "ordinary":
            bad = [row for row in LESSONS if ids[row[0]] == ids[row[1]]]
            if bad:
                pairs[:8] = choose.choices(bad, k=8)
                seen.append([step, ids, pairs[:8]])
        i, j, q = torch.tensor(pairs).T
        a, b = torch.cat((i, j)), q.repeat(2)
        # Exact marginal likelihood over discrete transmissions. No soft packet at test.
        p = (w[a] * r[:, b, Y[a, b]].T).sum(1)
        loss = -p.clamp_min(1e-12).log().mean()
        if arm == "contrast":
            overlap = (w[i]*w[j]).sum(1)
            loss = loss + (overlap*(Y[i, q] != Y[j, q])).mean()
        if step in (0, 20, 40, 80, 120, 159):
            history[step] = [ids, int((r.detach().argmax(2)[ids] == Y).sum())]
        opt.zero_grad()
        loss.backward()
        opt.step()
    ids = writer(m).detach().argmax(1)
    r = reader(m).detach()
    opt = torch.optim.AdamW(m[2].parameters(), lr=.006)
    for _ in range(160):
        x, f, q = torch.tensor([(rng.randrange(8), rng.randrange(3), rng.randrange(3))
                                for _ in range(32)]).T
        p = (editor(m)[ids[x], f]*r[:, q, Y[FLIP[x, f], q]].T).sum(1)
        opt.zero_grad()
        (-p.clamp_min(1e-12).log().mean()).backward()
        opt.step()
    return dict(weights=m.state_dict(), history=history, lessons=seen)


@torch.no_grad()
def freeze(path):
    data = torch.load(path, weights_only=True, map_location="cpu")
    m = models(0)
    m.load_state_dict(data["weights"])
    w = writer(m).argmax(1)
    r = reader(m).argmax(2)
    u = editor(m).argmax(2)
    return dict(w=w.tolist(), r=r.tolist(), u=u.tolist(),
                reverse=reader(m, True).argmax(2).tolist(), history=data["history"],
                lessons=len(data["lessons"]))


if __name__ == "__main__":
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", action="store_true")
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    for seed, arm in product(SEEDS, ARMS):
        start = time.perf_counter()
        path = ROOT / f"{arm}{seed}.pt"
        if args.train:
            torch.save(fit(seed, arm), path)
        d = freeze(path)
        print(path.stem, d["w"], [v[1] for v in d["history"].values()],
              int((torch.tensor(d["r"])[d["w"]] == Y).sum()),
              round(time.perf_counter()-start, 2), flush=True)
