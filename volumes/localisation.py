"""Does localisation need the quiet background? (owner RESEARCH 12-13 17:11)

Reversible ring s(t+1)[i] = f(s_t[i], s_t[i+1]) XOR s(t-1)[i] (as in between_worlds_probe.py). For pairs of
worlds that differ in one bit of the current row, measure the mean reach of the difference (farthest differing
cell from the flipped one, in either row) after t steps, over many worlds. Backgrounds vary the previous row
(empty, full, random) and the density of 1s in the current row.
Run: python volumes/localisation.py [--n 32] [--worlds 4000] [--json out]
"""
import argparse
import json

import numpy as np

RULES = {'AND': 8, 'NOR': 1, 'a&~b': 4, '~a&b': 2, 'OR': 14, 'XOR': 6}


def step(rule, prev, cur):
    a, b = cur, np.roll(cur, -1, axis=1)
    f = np.zeros_like(cur)
    for k, (x, y) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        if (rule >> k) & 1:
            f |= (a == x) & (b == y)
    return cur, f ^ prev


def reach(rule, n, worlds, density, prev_mode, T, rng):
    cur = (rng.random((worlds, n)) < density)
    if prev_mode == 'empty':
        prev = np.zeros_like(cur)
    elif prev_mode == 'full':
        prev = np.ones_like(cur)
    else:
        prev = rng.random((worlds, n)) < 0.5
    c0 = n // 2
    cur2 = cur.copy()
    cur2[:, c0] ^= True
    prev2 = prev.copy()
    dist = np.array([min(abs(k - c0), n - abs(k - c0)) for k in range(n)])
    out = []
    p1, c1, p2, c2 = prev, cur, prev2, cur2
    for t in range(T + 1):
        d = (c1 ^ c2) | (p1 ^ p2)
        far = np.where(d, dist[None, :], -1).max(axis=1)
        out.append(float(far.mean()))
        p1, c1 = step(rule, p1, c1)
        p2, c2 = step(rule, p2, c2)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--n', type=int, default=32)
    ap.add_argument('--worlds', type=int, default=4000)
    ap.add_argument('--T', type=int, default=64)
    ap.add_argument('--json')
    a = ap.parse_args()
    rng = np.random.default_rng(0)
    rep = {}
    print(f'ring {a.n}, {a.worlds} random worlds per cell, mean reach of a one-bit difference at t = 8, 16, 32, 64')
    for name, rule in RULES.items():
        for prev_mode in ('empty', 'full', 'random'):
            r = reach(rule, a.n, a.worlds, 0.5, prev_mode, a.T, rng)
            rep[f'{name}/{prev_mode}/0.5'] = r
            print(f'{name:5} previous row {prev_mode:6} density 0.50: {[round(r[t], 2) for t in (8, 16, 32, 64)]}')
    for name in ('AND', 'a&~b'):
        for dens in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
            r = reach(RULES[name], a.n, a.worlds, dens, 'empty', a.T, rng)
            rep[f'{name}/empty/{dens}'] = r
            print(f'{name:5} previous row empty  density {dens:.2f}: {[round(r[t], 2) for t in (8, 16, 32, 64)]}')
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(rep, f)


if __name__ == '__main__':
    main()
