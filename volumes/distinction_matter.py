"""Renewal on #51 and on an unbounded line. Python 3.10+."""
import argparse
from collections import Counter
if __package__:
    from .causal_universe import WORLDS, grow, observe
else:
    from causal_universe import WORLDS, grow, observe


def old_world():
    graph, ids = grow(WORLDS[2], 0)
    depth = observe(graph)[-1]
    layers = [[e for e in ids if depth(e) == d] for d in range(9)]
    for mode in ('potential','strict','silence'):
        totals = Counter()
        for word in range(256):
            event = {e:(word >> i) & 1 for i,e in enumerate(ids[:8])}
            for e in ids[8:]:
                a,b = graph[e]
                if mode == 'strict' and (a not in event or b not in event):
                    continue
                value = event.get(a,0) ^ event.get(b,0)
                if value or mode == 'potential':
                    event[e] = value
            totals.update(depth(e) for e in event)
        print(mode, 'events per depth across 256 starts', [totals[d] for d in range(len(layers))])


def strict_ring():
    # Follow the undirected contacts once. Children on neighbouring edges
    # share one parent, so the next round has exactly the same cyclic order.
    order = [0]
    while len(order) < 8:
        order.append(next(v for pair in WORLDS[2] if order[-1] in pair
                          for v in pair if v not in order))
    assert any(set(pair) == {order[-1],0} for pair in WORLDS[2])

    def advance(row, outputs):
        return ''.join(outputs[int(a)] if a != b and '-' not in (a,b) else '-'
                       for a,b in zip(row,row[1:]+row[:1]))

    print('world 2 cycle order',order,'output table is (01,10)')
    for outputs in ('00','01','10','11'):
        endings = Counter()
        for word in range(256):
            row = ''.join(str((word >> i) & 1) for i in order)
            seen = {}
            while row != '-'*8 and row not in seen:
                seen[row] = len(seen)
                new = advance(row,outputs)
                # Reverse with site zero anchored; edge indices reverse too.
                assert advance(row[0]+row[:0:-1],outputs[::-1]) == new[::-1]
                row = new
            endings[len(seen)-seen[row] if row in seen else 0] += 1
        print(outputs, 'period counts (0 extinct)',dict(endings))


def step(s, rule):
    # Outside the finite neighbourhood every input is 000 and stays silent.
    around = {x+k for x in s for k in (-1,0,1)}
    return {x for x in around if rule & (1 << (4*(x-1 in s)+2*(x in s)+(x+1 in s)))}


def seed(word):
    return {i for i,c in enumerate(word) if c=='1'}


def cycle(s, rule):
    seen = {}
    for tick in range(33):
        if not s:
            return 'dead',0,0
        left = min(s)
        key = tuple(sorted(x-left for x in s))
        if key in seen:
            t,x = seen[key]
            period, shift = tick-t, left-x
            return ('fixed shape' if period==1 else 'moving' if shift else 'stationary'), period, shift
        seen[key] = tick,left
        s = step(s,rule)
    return 'unresolved',0,0


def mirror(rule):
    return sum(((rule >> i)&1) << int(f'{i:03b}'[::-1],2) for i in range(8))


def audit():
    old_world()
    strict_ring()
    counts = Counter()
    rules = {'stationary':set(), 'moving':set()}
    slow = 0
    for r in range(0,128,2):
        for i in range(1,64,2):
            s = seed(bin(i)[2:])
            kind,p,dx = cycle(s,r)
            counts[kind] += 1
            if kind in rules:
                rules[kind].add(r)
                slow += 0 < abs(dx) < p
            assert step({-x for x in s},mirror(r)) == {-x for x in step(s,r)}
    print('64 rules x 32 seeds:',dict(counts))
    for k,rs in rules.items():
        print(k,sorted(rs),'symmetric',sorted(r for r in rs if mirror(r)==r))
    print('moving slower than one site per tick',slow)
    for r,w in [(6,'11'),(108,'111')]:
        s = seed(w)
        for x in sorted(s):
            a,b = s,s-{x}
            print('rule',r,'remove site',x,'cycle',cycle(b,r))
            for t in range(1,5):
                a,b = step(a,r),step(b,r)
                print(t,sorted(a),'vs',sorted(b))
    print('rule 6 add site two away',cycle({0,2},6))


def show(rule, word, ticks):
    s = seed(word)
    print('rule',rule,'seed',word,cycle(s,rule))
    for t in range(ticks+1):
        print(f'{t:2}', ''.join('#' if x in s else '.' for x in range(-ticks,len(word)+ticks)))
        s = step(s,rule)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit',action='store_true')
    p.add_argument('--rule',type=int,default=108)
    p.add_argument('--seed',default='101')
    p.add_argument('--ticks',type=int,default=8)
    a = p.parse_args()
    if a.rule not in range(0,128,2) or not a.seed or set(a.seed)-set('01') or a.ticks < 0:
        p.error('Choose an even rule 0..126, a binary seed and nonnegative ticks.')
    if a.audit:
        audit()
        show(6,'1',6)
    show(a.rule,a.seed,a.ticks)
