"""Consequences after two river transits. Only physical sites enter tick()."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import random

from mendel.branch_field import grow_priority, priority, grow_question, question
from volumes.branch_field import neighbour
from .branch_school import train, PATHS, QUESTIONS

AB, AD, AC = QUESTIONS.values()


def walk(row, i, offset):
    path = [tuple(row['ports'][i])]
    for k in row['walks'][row['order'][512*(offset//128)+128*i+offset%128]]:
        path.append(neighbour(path[-1], int(k)))
    return path


def signed(q, sign):
    return tuple(sign*x for x in q)


def trials(row, epoch):
    """Growth walks for experience, separate probe streams for frozen testing."""
    rng = random.Random(10000*epoch + row['seed'])
    cases = []
    if epoch:
        # Never choose training cases using desired answers.
        for rep, i, bg, polarity in product(range(12), range(4), range(2), (-1, 1)):
            j = (i+rng.randrange(1,4)) % 4
            old = signed(AB, rng.choice((-1,1)))
            new = signed(AD, polarity)
            cases.append((i,j,bg,old,new,1,walk(row,i,rng.randrange(128)),
                          walk(row,j,rng.randrange(128)),rng.random()))
    else:
        for i,j,s,t,gap in product(range(4),range(4),(-1,1),(-1,1),(2,3)):
            if i != j:
                a = walk(row,i,rng.randrange(128,256))
                b = walk(row,j,rng.randrange(128,256))
                for bg in (0,1):
                    cases.append((i,j,bg,signed(AC,s),signed(AB,t),gap,a,b,0.))
    rng.shuffle(cases)
    return cases


def present(net, case, *, swap=False):
    """Return all emitted signs to the environment. Score attribution separately."""
    i,j,bg,old,new,gap,a,b,_ = case
    if hasattr(net, 'sense'):
        net.sense(bg ^ swap)
    net.field.settle(old, cut=True)
    by_wave = [[], []]
    delivered = []
    for t in range(max(len(a),gap+len(b))):
        if t == gap:
            net.field.settle(new, cut=True)
        x = a[t] if t < len(a) else None
        y = b[t-gap] if 0 <= t-gap < len(b) else None
        for site, value in net.tick({x,y}-{None}).items():
            delivered.append(value)
            if x != y:
                by_wave[int(site == y)].append(value)
    for _ in range(6):
        net.tick(())
    return delivered, by_wave


def finish(case, world):
    i, _, bg = case[:3]
    return bool(world[i] ^ bg)


def experience(net, cases, world, forced=None):
    outcomes = []
    for n, case in enumerate(cases):
        delivered, _ = present(net, case)
        i,j,_,old,new = case[:5]
        # Two bins. No packet attribution or information about the culprit.
        demand = [(old if finish(case, world) else new)[i], new[j]]
        paid = sorted(delivered) == sorted(demand)
        if case[-1] < .15:
            paid = not paid
        outcome = (1 if paid else -1) if forced is None else forced[n]
        net.consequence(outcome)
        outcomes.append(outcome)
    return outcomes


def exam(net, cases, world, swap=False):
    c = Counter()
    background = getattr(net, "background", None)
    for case in cases:
        i,j,_,old,new = case[:5]
        delivered, replies = present(net, case, swap=swap)
        if hasattr(net, 'consequence'):
            net.consequence(0)
        kind = 'same' if old[i] == new[i] else ('finish' if finish(case,world) else 'switch')
        first = old[i] if finish(case, world) else new[i]
        right = len(delivered) == 2 and replies == [[first],[new[j]]]
        c[kind] += int(right)
        c['right'] += int(right)
        c['opposite'] += int(len(delivered) == 2 and replies == [[old[i] if not finish(case,world) else new[i]],[new[j]]])
        c['bins'] += int(sorted(delivered) == sorted([first,new[j]]))
        c['both_single'] += int(len(delivered)==2 and all(len(r)==1 for r in replies))
        c['follower'] += int(replies[1] == [new[j]])
    if background is not None:
        net.sense(background)
    return c


def assay(row):
    rng = random.Random(90000 + row['seed'])
    world = [0,0,1,1]
    rng.shuffle(world)
    reverse = [1-v for v in world]
    fit, test, adapt = (trials(row,i) for i in (1,0,2))

    def grow():
        net = grow_priority(priority(), row['ports'])
        train(row, net.field)
        return net

    net = grow()
    carry = grow_question(question(), row['ports'])
    train(row, carry.field)
    initial = net.checkpoint()
    cold = exam(net, test, world)
    assert net.checkpoint() == initial
    outcomes = experience(net, fit, world)
    learned = net.checkpoint()
    scores = dict(broadcast=cold, carry=exam(carry,test,world), learned=exam(net,test,world),
                  swap=exam(net,test,world,True))
    assert net.checkpoint() == learned
    rng.shuffle(outcomes)
    sham = grow()
    experience(sham, fit, world, outcomes)
    scores['shuffle'] = exam(sham,test,world)
    experience(net, adapt, reverse)
    scores['relearned'] = exam(net, test, reverse)
    return dict(seed=row['seed'], world=world, sites=len({p for p,b in net.weights}), arms=scores)


def report(rows):
    for k in rows[0]['arms']:
        print(k,dict(sum((Counter(r['arms'][k]) for r in rows),Counter())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=int, default=237)
    parser.add_argument('--stop', type=int, default=261)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    rows = [assay(r) for r in json.loads(PATHS.read_bytes()) if args.start <= r['seed'] < args.stop]
    report(rows)
    if args.save:
        args.save.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')
