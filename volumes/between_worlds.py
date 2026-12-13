"""Patterns between worlds (owner 12-13 16:23, many-worlds): reversible ring s(t+1) = f(s_t[i], s_t[i+1]) XOR s(t-1)[i].
For every pair of worlds that differ in one starting bit, count how many different difference patterns appear across all
worlds at each depth. f = xor (linear), or, and. Run: python volumes/between_worlds.py"""
import sys
from collections import Counter
F = {'xor': lambda a, b: a ^ b, 'or': lambda a, b: a | b, 'and': lambda a, b: a & b}
def run(n, f, x, T):
    prev, cur = [0]*n, [(x >> i) & 1 for i in range(n)]
    out = [tuple(cur)]
    for t in range(T):
        prev, cur = cur, [F[f](cur[i], cur[(i+1) % n]) ^ prev[i] for i in range(n)]
        out.append(tuple(cur))
    return out
for n in (7, 8):
    T = 24
    for f in ('xor', 'or', 'and'):
        worlds = [run(n, f, x, T) for x in range(1 << n)]
        per_depth = []
        for t in range(T + 1):
            tot = 0
            for i in range(n):
                tot += len({tuple(a ^ b for a, b in zip(worlds[x][t], worlds[x ^ (1 << i)][t])) for x in range(1 << n)})
            per_depth.append(round(tot / n, 1))
        # are all worlds still distinct as whole histories? (reversible: yes)
        rows = Counter(len({w[t] for w in worlds}) for t in range(T + 1))
        print(f"ring {n} {f:3}: distinct one-bit differences across {1<<n} worlds, mean per bit, depth 0..{T}: {per_depth}")
