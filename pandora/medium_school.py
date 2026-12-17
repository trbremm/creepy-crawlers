"""Single-step transport of a trace left by a silent contact."""
from collections import Counter
import json
import random

from mendel.branch_field import medium, grow_priority, priority
from .priority_school import PATHS, AC, AB, signed, trials, train, experience, present, finish

EXCEPTIONS = (193, 194, 202, 213, 214)
SAMPLE = tuple(range(237,249))


def score(net, cases, world):
    result = Counter()
    for case in cases:
        i,j,_,old,new = case[:5]
        signs, replies = present(net, case)
        net.consequence(0)
        first = old[i] if finish(case, world) else new[i]
        exact = len(signs) == 2 and replies == [[first],[new[j]]]
        result.update(right=int(exact), conflict=int(exact and old[i] != new[i]),
                      missing=int(len(signs)<2), extra=int(len(signs)>2),
                      duplicate=int(any(len(r)>1 for r in replies)))
    return result


def assay(row):
    rng = random.Random(90000 + row['seed'])
    world = [0,0,1,1]
    rng.shuffle(world)
    fit = [(i,j,bg,signed(AC,q[0]),signed(AB,r[0]),*rest)
           for i,j,bg,q,r,*rest in trials(row, 1)]
    test = trials(row, 0)
    scores = {}
    for route in ('spike','local','shuffle','half','valve','flip','all'):
        card = priority() if route == 'spike' else medium('local' if route == 'shuffle' else route)
        net = grow_priority(card, row['ports'])
        train(row, net.field)
        payments = experience(net, fit, world, sham if route == 'shuffle' else None)
        if route == 'local':
            sham = payments.copy()
            rng.shuffle(sham)
        scores[route] = score(net, test, world)
    return dict(seed=row['seed'], arms=scores)


def report(rows):
    for group in (EXCEPTIONS, SAMPLE, (214,)):
        subset = [r for r in rows if r['seed'] in group]
        print(group)
        for route in subset[0]['arms']:
            print(route, dict(sum((Counter(r['arms'][route]) for r in subset), Counter())))


if __name__ == '__main__':
    rows = [assay(row) for row in json.loads(PATHS.read_bytes())
            if row['seed'] in EXCEPTIONS + SAMPLE]
    report(rows)

    (PATHS.parents[1]/'log/2026-12-17/medium.json').write_text(
        '[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n', encoding='utf8')
