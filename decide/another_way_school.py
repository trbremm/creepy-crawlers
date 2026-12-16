"""School a want-gated reconsideration reaction; evidence is a scaffold."""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'library'))
import density as dn
import school as sc

torch.set_num_threads(1)
dn.KEEP_HEAR = False
LAYOUT = [None, 'part', 'part']


def examples(rng, batch=24, ticks=24):
    # Want and failure evidence vary independently. Holds expose transitions.
    x = np.empty((batch, ticks, 2), dtype=np.float32)
    values = rng.uniform(0, 1, (batch, 2)).astype('float32')
    for t in range(ticks):
        change = rng.random((batch, 2)) < .12
        v = rng.uniform(0, 1, (batch, 2)).astype('float32')
        edge = rng.random((batch, 2)) < .4
        v = np.where(edge, (v > .5).astype('float32'), v)
        values = np.where(change, v, values)
        x[:, t] = values
    return torch.from_numpy(x)


def rollout(part, x, density, rng):
    strip = dn.DenseStrip([None, part, part], density, True, rng, sigma=.05)
    h = strip.zeros(len(x))
    output = []
    for t in range(x.shape[1]):
        h, arrows = strip.step(h, x[:, t, None, :])
        output.append(arrows[:, 1, 0])
    return torch.stack(output, 1)


def target(x):
    product = x[:, :, 0] * x[:, :, 1]
    return torch.cat([product[:, :1], product[:, :-1]], 1)


@torch.no_grad()
def evaluate(part, seed):
    result = {}
    x = examples(np.random.default_rng(77431), 128, 48)
    # At t=0 both runs start from rest; response is judged after settling.
    paired = torch.zeros(3, 48, 2)
    paired[0, :, :] = torch.tensor([1., 1.])
    paired[1, :, :] = torch.tensor([0., 1.])
    paired[2, :24, :] = torch.tensor([1., 1.])
    paired[2, 24:, :] = torch.tensor([1., 0.])
    for density in (.5, 1., 2., 3.):
        rng = np.random.default_rng(seed + int(density * 100))
        y = rollout(part, x, density, rng)
        p = rollout(part, paired, density, np.random.default_rng(seed + int(density * 100)))
        result[str(density)] = dict(rmse=float(torch.sqrt(((y[:, 4:] - target(x)[:, 4:]) ** 2).mean())),
                                    separation=float((p[0, -6:] - p[1, -6:]).mean()),
                                    release=float(p[2, 18:24].mean() - p[2, -6:].mean()))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--steps', type=int, default=600)
    ap.add_argument('--tag', default='screen')
    args = ap.parse_args()
    rng = np.random.default_rng(1000 + args.seed)
    torch.manual_seed(args.seed)
    net = sc.Part(args.seed)
    opt = torch.optim.Adam(net.parameters(), lr=.01)
    start = time.time()
    for step in range(args.steps):
        density = 1. if step < 100 else float(rng.choice([.5, 1., 2., 3.]))
        x = examples(rng)
        y = rollout(net.part(), x, density, rng)
        loss = ((y[:, 3:] - target(x)[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.)
        opt.step()
        if (step + 1) % 100 == 0:
            print(f'seed {args.seed} step {step + 1} loss {loss.item():.4f} seconds {time.time()-start:.1f}', flush=True)
    part = net.part(True)
    scores = evaluate(part, 811)
    ready = all(scores[k]['rmse'] <= .12 and scores[k]['separation'] >= .4 and scores[k]['release'] > 0 for k in ('1.0', '2.0', '3.0'))
    out = ROOT / 'decide' / 'results' / f'another_way_{args.tag}_s{args.seed}_20261211'
    if out.with_suffix('.pt').exists() or out.with_suffix('.json').exists():
        raise FileExistsError(out)
    torch.save(part, out.with_suffix('.pt'))
    out.with_suffix('.json').write_text(json.dumps(dict(seed=args.seed, steps=args.steps, scores=scores, ready=ready,
        target='one-tick-late want times externally supplied failure evidence', trained_on='synthetic only'), indent=2) + '\n')
    print(json.dumps(dict(seed=args.seed, ready=ready, scores=scores)), flush=True)


if __name__ == '__main__':
    main()
