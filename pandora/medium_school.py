"""Single-step transport of a trace left by a silent contact."""
from collections import Counter
import json
import random

from mendel.branch_field import medium, grow_priority, priority
from .priority_school import PATHS, AC, AB, signed, trials, train, experience, present, finish

EXCEPTIONS = (193, 194, 202, 213, 214)
SAMPLE = tuple(range(237,249))


def score(net, cases, world, *, paired=False):
    twins = {}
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
        if paired and old[i] != new[i]:
            # The frozen exam presents both backgrounds in shuffled order.
            key = i, j, old, new, case[5]
            pair = twins.setdefault(key, {})
            assert case[2] not in pair
            pair[case[2]] = (case[6:8], exact)
    if paired:
        assert len(twins) == 48
        for pair in twins.values():
            assert pair[0][0] == pair[1][0]
        result["both"] = sum(pair[0][1] and pair[1][1] for pair in twins.values())
    return result


def assay(row, *, paired=False):
    rng = random.Random(90000 + row['seed'])
    world = [0,0,1,1]
    rng.shuffle(world)
    fit = [(i,j,bg,signed(AC,q[0]),signed(AB,r[0]),*rest)
           for i,j,bg,q,r,*rest in trials(row, 1)]
    test = trials(row, 0)
    scores = {}
    routes = ('spike','local','shuffle','penalty','unpaid') if paired else (
        'spike','local','shuffle','half','valve','flip','all')
    for route in routes:
        card = priority() if route == 'spike' else medium('local' if route in ('shuffle','penalty','unpaid') else route)
        net = grow_priority(card, row['ports'])
        train(row, net.field)
        forced = sham if route == 'shuffle' else None
        if route in ('penalty','unpaid'):
            forced = [-1 if route == 'penalty' else 0] * len(fit)
        payments = experience(net, fit, world, forced)
        if route == 'local':
            sham = payments.copy()
            rng.shuffle(sham)
        scores[route] = score(net, test, world, paired=paired)
    return dict(seed=row['seed'], arms=scores)


def report(rows):
    for group in (EXCEPTIONS, SAMPLE, (214,)):
        subset = [r for r in rows if r['seed'] in group]
        print(group)
        for route in subset[0]['arms']:
            print(route, dict(sum((Counter(r['arms'][route]) for r in subset), Counter())))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", action="store_true", help="require both colours to be correct")
    args = parser.parse_args()
    rows = [assay(row, paired=args.paired) for row in json.loads(PATHS.read_bytes())
            if row['seed'] in EXCEPTIONS + SAMPLE]
    report(rows)

    folder = PATHS.parent / 'results/valves'
    name = 'medium.json'
    if args.paired:
        baseline = json.loads((folder / name).read_bytes())
        for new, old in zip(rows, baseline, strict=True):
            assert new['seed'] == old['seed']
            for route in ('spike', 'local', 'shuffle'):
                counts = new['arms'][route].copy()
                counts.pop('both')
                assert counts == old['arms'][route]
        name = 'paired-choice.json'
    (folder / name).write_text(
        '[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n', encoding='utf8')
