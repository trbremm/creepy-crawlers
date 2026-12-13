"""School the hub's match part: a ring field that hears two arrows (query q, key k) through the port and says how well they agree,
target exp(8 (q.k - 1)) (1 when equal, ~0 when 90 degrees apart). Log 2026-12-13 15:02.

The ring is tensorvol/product.py's Ring (density-averaged read-out, settled): 4 ring slices, base constant, read-out harmonics 0-2,
inputs (qx, qy, kx, ky) each a first ripple. Why it can work without a twist (L98): the ring hears q + k as one arrow, and the mean of
tanh round a ring depends on |q + k|, which grows with q.k. Schooled at a density drawn per batch from 1/2x to 3x (even, jitter 0.08 rad).
  SEEDS=1,2,3 python hybrid/match_school.py   -> hybrid/results/match_s<seed>.json (weights + density test)"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tensorvol'))
import product as PR

BETA = 8.0


def pairs(B, rng):
    a = rng.uniform(0, 2 * np.pi, B)
    d = np.where(rng.random(B) < 0.5, rng.normal(0, 0.4, B), rng.uniform(-np.pi, np.pi, B))   # half near agreement, half anywhere
    x = np.stack([np.cos(a), np.sin(a), np.cos(a + d), np.sin(a + d)], 1)
    return x, np.exp(BETA * (np.cos(d) - 1))


def school(seed, steps):
    rng = np.random.default_rng(seed); net = PR.Ring(4, 0, (0, 1, 2), rng, 4); st = {}
    for t in range(1, steps + 1):
        x, y = pairs(256, rng); th = net.draw(float(np.exp(rng.uniform(np.log(0.5), np.log(3.0)))), rng)
        out, cache = net.forward(x, th); g = net.grad(2 * (out - y) / len(y), cache)
        PR.adam_step(net.P, g, st, 0.02 * (0.1 if t > 0.8 * steps else 1.0), t)
    return net


def test(net):
    x, y = pairs(4096, np.random.default_rng(999)); res = {}
    for how in ('jit', 'jit2'):          # jit: product.place's even ring with 0.08 rad jitter; jit2: a second 0.08 rad shake on top
        for m in (0.5, 1, 2, 3):
            r = []
            for d in range(20):
                th = PR.place(m, np.random.default_rng(10000 + 100 * d + int(10 * m)), 'even')
                if how == 'jit2': th = th + PR.JIT * np.random.default_rng(77 + d).standard_normal(len(th))
                out, _ = net.forward(x, th); r.append(float(np.sqrt(((out - y) ** 2).mean())))
            res[f'{how}_{m:g}'] = dict(median=round(float(np.median(r)), 4), worst=round(float(max(r)), 4))
    return res


def main():
    steps = int(os.environ.get('STEPS', '4000'))
    for seed in [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]:
        t0 = time.time(); net = school(seed, steps); sc = test(net)
        print(seed, {k: v['median'] for k, v in sc.items()}, f'{time.time() - t0:.0f}s', flush=True)
        json.dump(dict(seed=seed, steps=steps, beta=BETA, ring=dict(hb=0, hr=[0, 1, 2], slices=4, n0=PR.N0),
                       P={k: np.round(v, 6).tolist() for k, v in net.P.items()}, rmse=sc,
                       made_of='volume', port=dict(inputs=['q arrow', 'k arrow'], output='match weight ~ exp(8(q.k-1))'),
                       note='research part for hybrid/, not on the shelf'), open(f'{HERE}/results/match_s{seed}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
