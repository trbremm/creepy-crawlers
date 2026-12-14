"""A finite closure experiment. Run python -m ouroboros.spark from the root."""
import json
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

from basis.language import read, rows

HERE = Path(__file__).parent
PICK = json.loads((HERE.parent/'basis/extended.json').read_text())['pick']
TREE = json.loads((HERE/'evidence.json').read_text())['mirror']['tree']
U = range(16)
FULL = (1 << len(U)) - 1
X, Y = (sum(((k >> bit) & 1) << k for k in U) for bit in (1, 0))


def pick(a, b, c):
    return (a & b) | (~a & c)


def bit(mask, k):
    return mask >> k & 1


def atoms(generators):
    groups = {}
    for k in U:
        key = tuple(bit(g, k) for g in generators)
        groups.setdefault(key, []).append(k)
    return list(groups.values())


def spark(generators, seed):
    # Shuffled sweeps. New results can be used in the next sweep. Stop only
    # after checking every triple, even if a long quiet spell comes first.
    rng = Random(seed)
    shelf = dict.fromkeys(generators)
    counts, spent = [len(shelf)], 0
    while True:
        triples = list(product(shelf, repeat=3))
        rng.shuffle(triples)
        for args in triples:
            shelf.setdefault(pick(*args), args)
        spent += len(triples)
        counts.append(len(shelf))
        if counts[-1] == counts[-2]:
            return shelf, counts, spent


def all_unions(groups):
    family = {0}
    for group in groups:
        atom = sum(1 << k for k in group)
        family |= {s | atom for s in family}
    return family


def diagonal(names):
    # External evaluator gives the k-th predicate its own address.
    return sum((1-bit(mask, k)) << k for k, mask in enumerate(names))


def split(groups, d, detector):
    refined = []
    for group in groups:
        same, other = [], []
        for k in group:
            (other if detector[bit(d, group[0]), bit(d, k)] else same).append(k)
        refined.extend(g for g in (same, other) if g)
    return refined


def run():
    assert ''.join(str(pick(*r)) for r in rows(3)) == PICK
    detector = {(a,b): read(TREE, dict(a=a,b=b), {'pick':PICK}) for a,b in rows(2)}
    assert list(detector.values()) == [0,1,1,0]
    generators = [0,FULL,X,Y]
    groups = atoms(generators)
    expected = all_unions(groups)
    results, orders = [], set()
    for seed in range(64):
        proof, counts, spent = spark(generators,seed)
        assert set(proof) == expected
        orders.add(tuple(proof))
        results.append((counts,spent))
    print('orders',len(orders),'first trajectory and attempts',results[0])
    print('base, no constants',len(expected),len(spark([X,Y],0)[0]))
    # What if the run itself supplies the numbering?
    inherited = [diagonal(order) for order in sorted(orders)]
    families = [frozenset(all_unions(split(groups,t,detector))) for t in inherited]
    assert all(t not in expected for t in inherited)
    print('inherited names',len(set(inherited)),'distinct diagonals',
          len(set(families)),'distinct families',dict(sorted(Counter(map(len,families)).items())))
    for seed in range(3):
        order = tuple(spark(generators,seed)[0])
        t = diagonal(order)
        print(seed, [m & 15 for m in order], format(t,'016b')[::-1],
              len(all_unions(split(groups,t,detector))))
    assert len({diagonal(sorted(order)) for order in orders}) == 1
    names = sorted(expected)
    d = diagonal(names)
    assert d not in expected and all(bit(d,k)!=bit(m,k) for k,m in enumerate(names))
    # Impossible to supply d on old pins if two matching inputs disagree.
    collisions = [(i,j) for i in U for j in range(i+1,16)
                  if i%4==j%4 and bit(d,i)!=bit(d,j)]
    assert collisions
    refined = split(groups,d,detector)
    cut = split(groups,d,dict.fromkeys(detector,0))
    assert cut == groups
    proof, counts, spent = spark(generators+[d],0)
    assert set(proof) == all_unions(refined) == all_unions(atoms(generators+[d]))
    print('diagonal by address',''.join(str(bit(d,i)) for i in U))
    print('first collision',collisions[0],'classes',groups,'->',refined)
    print('with readout',counts,spent,'cut classes',len(cut))
    # For permutations, count unions analytically, without growing large trees.
    sizes = Counter()
    for seed in range(64):
        shuffled = names.copy()
        Random(seed).shuffle(shuffled)
        t = diagonal(shuffled)
        assert t not in expected
        classes = split(groups,t,detector)
        assert all_unions(classes) == all_unions(atoms(generators+[t]))
        sizes[2**len(classes)] += 1
    print('renamed catalogues, predicted family sizes',dict(sorted(sizes.items())))


if __name__ == '__main__':
    run()
