"""Frozen shelf number-to-angle with a geometric twist for want × evidence."""
import json
import math
import numpy as np
import torch

from another_way_school import ROOT, dn, examples, target


def run(part, x, density, rng):
    strip = dn.DenseStrip([None, part, part], density, True, rng, sigma=.05)
    h = strip.zeros(len(x)); outputs = []
    for t in range(x.shape[1]):
        evidence = x[:, t, 1]
        field = torch.stack([evidence, torch.zeros_like(evidence)], -1)[:, None, :]
        h, arrows = strip.step(h, field)
        direction = arrows[:, 1]
        norm = torch.linalg.vector_norm(direction, dim=-1).clamp(min=1e-8)
        delayed_want = x[:, max(0, t-1), 0]
        outputs.append(delayed_want * direction[:, 0] / norm)
    return torch.stack(outputs, 1)


def main():
    x = examples(np.random.default_rng(952113), 256, 64)
    p = torch.zeros(4, 64, 2)
    p[0, :, :] = torch.tensor([1., 1.]); p[1, :, :] = torch.tensor([0., 1.])
    p[2, :, :] = torch.tensor([1., 0.]); p[3, :32, :] = torch.tensor([1., 1.]); p[3, 32:, :] = torch.tensor([1., 0.])
    results = []
    for seed in (1, 2, 3):
        part = torch.load(ROOT / f'library/parts/nangle_avg_s{seed}.pt', weights_only=True)
        for density in (.5, 1., 2., 3.):
            placement = 1919 + int(density * 10)
            with torch.no_grad():
                y = run(part, x, density, np.random.default_rng(placement))
                probe = run(part, p, density, np.random.default_rng(placement))
            results.append(dict(seed=seed, density=density,
                rmse=float(torch.sqrt(((y[:, 4:] - target(x)[:, 4:]) ** 2).mean())),
                high=float(probe[0, -8:].mean()), no_want=float(probe[1, -8:].mean()),
                no_evidence=float(probe[2, -8:].mean()), released=float(probe[3, -8:].mean())))
    path = ROOT / 'decide/results/another_way_twist_bench_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(results, f, indent=1)
    print(json.dumps(results, indent=1))


if __name__ == '__main__':
    main()
