"""Immediate feedback. Truth and answer are outside the Scientist."""
from itertools import permutations
from collections import Counter
from cambrian.inquiry import Scientist
from .spark import FULL, X, Y, spark, bit

def play(pool, columns, truth, visits, q, tie):
    mind = Scientist(pool)
    if q is not None:
        mind.observe(columns[q], bit(truth, q))
    votes = []
    for x in visits:
        margin = 2*sum(columns[x][i] for i in mind.live)-len(mind.live)
        guess = int(margin > 0) if margin else tie
        votes.append((guess != bit(truth, x), margin))
        mind.observe(columns[x], bit(truth, x))
    return votes

def run():
    witness = None
    shelves = [tuple(m & 15 for m in spark([0,FULL,X,Y],s)[0]) for s in range(64)]
    columns = {x:[bit(i,x) for i in range(16)] for x in range(4)}
    for size in range(4,17):
        totals = Counter()
        for seed, shelf in enumerate(shelves):
            pool = shelf[:size]
            q = Scientist(pool).choose(columns, dict.fromkeys(columns,1))
            for order in permutations(sorted(set(columns)-{q})):
                for truth in pool:
                    for tie in (0,1):
                        a,p = [play(pool,columns,truth,order,x,tie) for x in (q,None)]
                        gains = [int(j)-int(i) for (i,_),(j,_) in zip(a,p)]
                        totals['runs'] += 1
                        totals['rescues'] += gains.count(1)
                        totals['harms'] += gains.count(-1)
                        if sum(gains)>=2:
                            totals['double'] += 1
                            if all(m for _,m in a+p):
                                totals['strict'] += 1
                                if witness is None:
                                    witness = seed,pool,q,truth,order,a,p
                        if size==16:
                            assert a==p or [v for v,_ in a]==[v for v,_ in p]
        print(size,dict(totals))
    print('strict witness',witness)

if __name__ == '__main__':
    run()

    columns = {x:[bit(i,x) for i in range(16)] for x in range(4)}
    # Exploratory witness from scanning subsets after the registered test.
    pool = (0,1,2,3,4,5,6,8,10,13,15)
    q = Scientist(pool).choose(columns, dict.fromkeys(columns,1))
    assert q == 0
    for tie in (0,1):
        a,p = [play(pool,columns,13,(2,3),x,tie) for x in (q,None)]
        assert a == [(False,1)]*2 and p == [(True,-1)]*2
    print('outside prefixes',pool,q,13,(2,3),a,p)
