"""Fly-only school. Run from repository root. No BOLT examples or test worlds."""
from pathlib import Path
import json
import sys
import torch as t
from torch.nn.functional import binary_cross_entropy_with_logits as loss

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "library"))
import lib

t.set_num_threads(1)


def field(p, gaps, age, offsets):
    # Unit of time = 100 ms. Average over local placements at each learned centre.
    a, b = offsets
    d = gaps[:, :, None, None] - p['ear'][:, None] - a
    response = t.exp(-0.5 * (d / p['width'].exp())**2).mean(-1)
    pair = p['gain'].exp() * response + p['floor']
    position = pair.sigmoid() @ t.tensor([1., -1.])
    delta = position[:, None, None, :] - p['sites'][:, None, :] - b
    near = t.exp(-0.5 * delta.square().sum(-1) / p['radius'].exp()**2)
    drive = near.mean((1, 2)) * t.exp(-0.5 * (age / p['tau'].exp())**2)
    return pair, p['power'].exp() * drive + p['rest']


def placement(n):
    return [0.05 * t.randn(2, n), 0.05 * t.randn(2, n, 3)]


def train(seed):
    t.manual_seed(seed)
    p = dict(ear=t.tensor([.7, 1.3]), width=t.tensor(-1.3), gain=t.tensor(2.5),
             floor=t.tensor(-6.), sites=.3*t.randn(2, 3), radius=t.tensor(.15),
             power=t.tensor(3.), rest=t.tensor(-4.), tau=t.tensor(.4))
    with t.no_grad():
        for v in p.values():
            v.add_(.04 * t.randn_like(v))
    opt = t.optim.Adam([v.requires_grad_() for v in p.values()], lr=.025)
    for i in range(900):
        bits = t.randint(2, (128, 3))
        u = t.rand(128, 3)
        x = t.where(bits.bool(), 1.13 + .45*u, .48 + .35*u)
        # Pad missing events and insert silence into the history.
        missing = t.rand_like(x) < .08
        x[missing] = 4.
        target = t.nn.functional.one_hot(bits, 2).float()
        target[missing] = 0.
        age = t.rand(128)*1.6 + (t.rand(128) < .22)*3.2
        y = (bits.diff().abs().all(1) & ~missing.any(1) & (age < 2)).float()
        pair, seq = field(p, x, age, placement([4, 8, 16, 24][i % 4]))
        cost = loss(pair, target) + loss(seq, y)
        opt.zero_grad()
        cost.backward()
        opt.step()
    return {k:v.detach() for k,v in p.items()}


if __name__ == '__main__':
    for seed in [1, 2, 3]:
        p = train(seed)
        print(seed, {k:v.tolist() for k,v in p.items()}, flush=True)
        name = f'rhythm_s{seed}'
        lib.save(name, p, dict(kind='radial', made_of='tensor', job='rhythm', seed=seed, ready=False,
                 port='pulse, dt seconds -> alternating, short, long',
                 school='fly/rhythm_school/train.py', scores='fly/rhythm_school/results.json',
                 scaffolds={'history':'three event delays (hand buffer)',
                            'pulse':'retinal or accelerometer peaks (hand detector)'},
                 held='Pending independent replication'))
        (HERE / f'{name}.json').write_text(json.dumps({k:v.tolist() for k,v in lib.load(name).items()}))
