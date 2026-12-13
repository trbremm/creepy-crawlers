"""Independent dynamic program, graph price and state-switch stress test."""
from collections import Counter
from itertools import permutations, product
import json

from .frontier import OLD, bit, cube, geometry, step, width


def cover(f,n):
    links = {a|b for a,b,x,y,z,w in cube(n)[1]
             if bit(f,x)==bit(f,w)!=bit(f,y)==bit(f,z)}
    return min(s.bit_count() for s in range(1<<n) if all(s&e for e in links))


def attainable(n):
    # Keep both orientations. Drop only strictly more expensive equivalent states.
    costs = {2:0}
    for size in range(1,n):
        new = {}
        for f,c in costs.items():
            for g in range(16):
                h = sum(((g>>(2*bit(f,i)))&3)<<(2*i) for i in range(1<<size))
                new[h] = min(new.get(h,n),c+int(g not in OLD))
        costs = new
    return costs


def check(n):
    counts = Counter()
    for f,cost in attainable(n).items():
        if not f or f&1:
            continue
        assert width(f,n)<=2 and cover(f,n)==cost==geometry(f,n)[2], (n,f,cost)
        counts[cost] += 1
    return counts


def switching(n):
    # Best peak switch count per (truth table, number of expensive slots).
    words = list(product(range(2),repeat=n))
    mask = (1<<len(words))-1
    costs = {}
    for gates in product(range(16),repeat=n-1):
        peak = f = 0
        for i,w in enumerate(words):
            state = changes = w[0]
            for g,x in zip(gates,w[1:]):
                y = step(g,state,x)
                changes += y!=state
                state = y
            peak = max(peak,changes)
            f |= state<<i
        if f&1:
            f ^= mask
        if f:
            k = f,sum(g not in OLD for g in gates)
            costs[k] = min(peak,costs.get(k,n))
    routed = {}
    for p in permutations(range(n)):
        ids = [sum(w[j]<<(n-1-i) for i,j in enumerate(p)) for w in words]
        for (f,c),peak in costs.items():
            k = sum(bit(f,j)<<x for x,j in enumerate(ids)),c
            routed[k] = min(peak,routed.get(k,n))
    old = {f for f,c in routed if not c}
    result = {}
    for cap,price in product((2*n-1,2*n),(1,2,3)):
        passed = {(f,c) for (f,c),peak in routed.items() if n+peak+(price-1)*c<=cap}
        baseline = {f for f,c in passed if not c}
        expanded = {f for f,c in passed}
        result[f"cap{cap}_price{price}"] = dict(threshold=len(baseline),
            structural_rescue=len(expanded-old),energy_only=len((expanded&old)-baseline))
    return result


if __name__=="__main__":
    print(json.dumps({n:check(n) if n>4 else switching(n) for n in range(3,7)},indent=2))
