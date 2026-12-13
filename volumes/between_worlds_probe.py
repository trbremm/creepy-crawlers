"""Probe the patterns between worlds of the reversible ring (owner RESEARCH 12-13 16:30).

s(t+1)[i] = f(s_t[i], s_t[i+1]) XOR s(t-1)[i] on a ring of N; every rule f of two bits (16 rules) gives a
permutation of the 2**(2N) states (prev, cur). Worlds start at (0, x).

For each rule and ring size, exactly:
  diff      number of distinct one-bit difference patterns across all worlds, mean per bit, by depth
  periods   period of every starting world (0, x), and their least common multiple
  cycles    cycle structure of the whole permutation (N <= 8)
Run: python volumes/between_worlds_probe.py [--sizes 4 5 6 7 8] [--depth 64] [--json out]
"""
import argparse
import json
from collections import Counter
from math import gcd

import numpy as np

NAMES = {0: '0', 1: 'NOR', 2: '¬a∧b', 3: '¬a', 4: 'a∧¬b', 5: '¬b', 6: 'XOR', 7: 'NAND',
         8: 'AND', 9: 'XNOR', 10: 'b', 11: '¬a∨b', 12: 'a', 13: 'a∨¬b', 14: 'OR', 15: '1'}
AFFINE = {0, 3, 5, 6, 9, 10, 12, 15}
# rule number: bit (2a+b) of the number is f(a, b)


def step_fn(n, rule):
    full = (1 << n) - 1

    def rot(c):  # bit i of result = bit i+1 of c
        return ((c >> 1) | (c << (n - 1))) & full

    t = [full if (rule >> k) & 1 else 0 for k in range(4)]

    def step(prev, cur):
        a, b = cur, rot(cur)
        na, nb = ~a & full, ~b & full
        f = (na & nb & t[0]) | (na & b & t[1]) | (a & nb & t[2]) | (a & b & t[3])
        return cur, f ^ prev
    return step


def diff_counts(n, rule, depth):
    step = step_fn(n, rule)
    x = np.arange(1 << n, dtype=np.int64)
    prev, cur = np.zeros_like(x), x.copy()
    out = []
    for t in range(depth + 1):
        tot = 0
        for i in range(n):
            tot += len(np.unique(cur ^ cur[x ^ (1 << i)]))
        out.append(tot / n)
        prev, cur = step(prev, cur)
    return out


def world_periods(n, rule, cap=1 << 20):
    step = step_fn(n, rule)
    x = np.arange(1 << n, dtype=np.int64)
    prev, cur = np.zeros_like(x), x.copy()
    period = np.zeros_like(x)
    for t in range(1, cap):
        prev, cur = step(prev, cur)
        hit = (period == 0) & (prev == 0) & (cur == x)
        period[hit] = t
        if (period > 0).all():
            break
    return period


def lcm_all(v):
    m = 1
    for p in set(int(a) for a in v):
        if p:
            m = m * p // gcd(m, p)
    return m


def cycle_structure(n, rule):
    step = step_fn(n, rule)
    s = np.arange(1 << (2 * n), dtype=np.int64)
    prev, cur = s >> n, s & ((1 << n) - 1)
    p2, c2 = step(prev, cur)
    nxt = (p2 << n) | c2
    seen = np.zeros(len(s), bool)
    lengths = Counter()
    for start in range(len(s)):
        if seen[start]:
            continue
        L, v = 0, start
        while not seen[v]:
            seen[v] = True
            v = nxt[v]
            L += 1
        lengths[L] += 1
    return dict(sorted(lengths.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sizes', type=int, nargs='+', default=[4, 5, 6, 7, 8])
    ap.add_argument('--depth', type=int, default=64)
    ap.add_argument('--cycles', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    rep = []
    for n in a.sizes:
        for rule in range(16):
            d = diff_counts(n, rule, a.depth)
            per = world_periods(n, rule)
            row = dict(n=n, rule=rule, name=NAMES[rule], affine=rule in AFFINE, diff=d,
                       diff_max=max(d), diff_tail_mean=float(np.mean(d[-16:])),
                       realign=[t for t, v in enumerate(d) if v == 1 and t > 0][:6],
                       periods=dict(sorted(Counter(int(p) for p in per).items())), lcm=lcm_all(per))
            if a.cycles and n <= 8:
                row['cycles'] = cycle_structure(n, rule)
            rep.append(row)
            print(f"N={n} {NAMES[rule]:5} {'affine' if row['affine'] else '      '} max diff {row['diff_max']:6.1f} "
                  f"tail {row['diff_tail_mean']:6.1f} realign {row['realign']}  world periods {row['periods']} lcm {row['lcm']}"
                  + (f"  cycles {row['cycles']}" if 'cycles' in row else ''))
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(rep, f)


if __name__ == '__main__':
    main()
