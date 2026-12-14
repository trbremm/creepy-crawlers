"""Run from anywhere with python -B lesson.py. No writes by default."""
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "agent_shelf" / "sprout"))
from sprout import Bud, GENOME, NAMES, COLORS, VOCAB

torch.set_num_threads(1)
names = torch.tensor([VOCAB.index(n) for n in NAMES])
verbs = torch.tensor([VOCAB.index(v) for v in COLORS[:4]])
x = torch.cartesian_prod(names, verbs)


def predict(model, rows):
    return model(x[rows])[:, -1].argmax(-1)


def audition(seed, fit, answers):
    torch.manual_seed(seed)
    bud = Bud(GENOME)
    opt = torch.optim.AdamW(bud.parameters(), lr=.012)
    for _ in range(120):
        loss = torch.nn.functional.cross_entropy(bud(x[fit])[:, -1], answers)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return bud.eval().requires_grad_(False)


def assemble(models, fit, review, labels, checks, policy):
    # No task keys, clean targets, fresh predictions or internal states here.
    ports = list(labels)
    available = list("ABCD")
    routes = dict.fromkeys(ports, "A")
    trace = []
    train = {k: predict(m, fit) for k, m in models.items()}
    val = {k: predict(m, review) for k, m in models.items()}

    def hits(port, k, use_review=False):
        a, b = (val, checks) if use_review else (train, labels)
        return int((a[k] == b[port]).sum())

    while ports:
        proposals = []
        for port in ports:
            donor = max(available, key=lambda k: hits(port, k))
            candidates = [port] if policy == "always" else [donor, port]
            for k in candidates:
                delta = [hits(port, k, r) - hits(port, "A", r) for r in (False, True)]
                gain = delta[int(policy == "review")]
                proposals.append((gain, k != port, port, k, delta))
        gain, reuse, port, key, delta = max(proposals)
        if policy != "always" and gain < 2:
            break
        trace.append(dict(port=port, key=key, fit_review_delta=delta))
        routes[port] = key
        if not reuse:
            available.append(key)
        ports.remove(port)
    return routes, trace


def experiment(seed):
    states = torch.load(HERE.parent / "blind_assembly" / "frozen" / f"{seed}.pt",
                        weights_only=True, map_location="cpu")
    models = {}
    for key, state in states.items():
        bud = Bud(GENOME)
        bud.load_state_dict(state)
        models[key] = bud.eval().requires_grad_(False)
    rng = np.random.default_rng(seed)
    tables = {k: names[np.stack([rng.permutation(8) for _ in range(4)], 1).flatten()]
              for k in "ABCD"}
    tables["N"] = names[rng.permutation(8)].repeat_interleave(4)
    split = np.stack([4*i + rng.permutation(4) for i in range(8)])
    fit, review, fresh = split[:, :2].flatten(), split[:, 2], split[:, 3]
    kinds = dict(zip("abcdef", rng.permutation(list("BCAANN")).tolist()))
    labels, checks = {}, {}
    for i, (p, k) in enumerate(kinds.items()):
        labels[p] = tables[k][fit]
        checks[p] = tables[k][review]
        if k == "A":
            idx = rng.choice(16, 8, replace=False)
            labels[p][idx] = names[(labels[p][idx] - names[0] + 1) % 8]
        models[p] = audition(1000*seed+i, fit, labels[p])
    result = dict(seed=seed, truth=kinds, fresh=fresh.tolist(),
                  parameters_per_bud=sum(t.numel() for t in bud.parameters()))
    for policy in ("review", "always", "fit"):
        routes, trace = assemble(models, fit, review, labels, checks, policy)
        scores = {p: int((predict(models[key], fresh) == tables[kinds[p]][fresh]).sum())
                  for p, key in routes.items()}
        result[policy] = dict(routes=routes, trace=trace, scores=scores,
                              total=sum(scores.values()), grown=sum(p == k for p,k in routes.items()))
    result["base"] = sum(int((predict(models["A"], fresh) == tables[k][fresh]).sum())
                         for k in kinds.values())
    result["retained"] = sum(int((predict(models[k], np.arange(32)) == tables[k]).sum())
                             for k in "ABCD")
    return result


if __name__ == "__main__":
    start = time.perf_counter()
    for s in (11, 29, 47):
        print(json.dumps(experiment(s)), flush=True)
    print(torch.__version__, time.perf_counter() - start, file=sys.stderr)
