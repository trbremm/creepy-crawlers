"""Offline assay. No planner, scorer, training labels or models in the field."""
import argparse
from collections import Counter, defaultdict
import json
from itertools import combinations
from pathlib import Path

from mendel.branch_field import grow, write
from volumes.branch_field import Field, neighbour

PATHS = Path(__file__).with_name('branch_paths.json')
QUESTIONS = {'AB': (1, 1, -1, -1), 'AD': (1, -1, -1, 1), 'AC': (1, -1, 1, -1)}


def train(row, field=None, start=0, stop=512):
    field = field or grow(write(), row['ports'])
    for j in range(start, stop):
        # Interleave four physical ports, independent of the question.
        i = j % 4
        steps = row['walks'][row['order'][128*i+j//4]]
        field.develop(row['ports'][i], map(int, steps))
    return field


def probes(row):
    # Compress identical stimuli for scoring only. No test-time writes.
    for i, origin in enumerate(row['ports']):
        start = 512 + 128*i
        for key, n in Counter(row['order'][start:start+128]).items():
            path = [tuple(origin)]
            for k in row['walks'][key]:
                path.append(neighbour(path[-1], int(k)))
            yield i, path, n


def inhibition(field):
    return {p: target for p in field.tissue if (target := field.contact(p)[1]) is not None}


def score(field, paths, q, terminal=False, first=False):
    totals = Counter(right=0, wrong=0, multiple=0, silent=0)
    fired = set()
    for i, path, n in paths:
        events = []
        for site in (path[-1:] if terminal else path):
            value = field.excite(site)
            if value:
                events.append(value)
                fired.add(site)
                if first:
                    break
        key = ('silent' if not events else 'multiple' if len(events)>1 else
               'right' if events[0] == q[i] else 'wrong')
        totals[key] += n
    totals['sites'] = len(fired)
    return totals


def feedback_origin(field, site):
    """Observer traces the first active cell along the learned return route."""
    for _ in range(field.card['reach']):
        site = field.outlet(site)
        if site is None or field.current(site):
            return site
    return None


def switches(field, paths):
    """Independent observer. Use one modal held-out walk per inlet before scoring."""
    modes = [max((v for v in paths if v[0] == i), key=lambda v: v[2]) for i in range(4)]
    outputs, shunts = {}, {}
    for name, q in QUESTIONS.items():
        field.settle(q)
        shunts[name] = inhibition(field)
        outputs[name] = [[(x, value) for x in path if (value := field.excite(x))]
                         for _, path, _ in modes]
    found = []
    for a, b in combinations(range(4), 2):
        pair = (a, b)
        good = {}
        for name, q in QUESTIONS.items():
            responses = [outputs[name][i] for i in pair]
            if all(len(r) == 1 and r[0][1] == q[i] for i, r in zip(pair, responses)):
                good[name] = [r[0][0] for r in responses]
        for shared, (x, y) in good.items():
            if x != y:
                continue
            for split, ends in good.items():
                if QUESTIONS[split][a] == QUESTIONS[split][b]:
                    continue
                if not all(z in shunts[shared] and modes[i][1].index(z) < modes[i][1].index(x)
                           for i, z in zip(pair, ends)):
                    continue
                field.settle(QUESTIONS[shared])
                junction, other = (feedback_origin(field, z) for z in ends)
                if junction is None or junction != other:
                    continue
                field.settle(QUESTIONS[shared], block=junction)
                if not all(field.excite(z) == QUESTIONS[shared][i] for z, i in zip(ends, pair)):
                    continue
                field.settle(QUESTIONS[shared])
                if any(field.excite(z) for z in ends):
                    continue
                found.append(dict(pair=pair, shared=shared, split=split, junction=junction, sink=x, upstream=ends,
                                  counts=[modes[i][2] for i in pair]))
    return found


def assay(row):
    field = train(row)
    paths = list(probes(row))
    short = grow(dict(write(), reach=1), row['ports'])
    train(row, short)
    rotated = Field.restore(field.checkpoint())
    for cell in rotated.tissue.values():
        cell[4:] = cell[5:] + cell[4:5]
    results = defaultdict(Counter)
    for name, q in QUESTIONS.items():
        field.settle(q)
        fixed = inhibition(field)
        rotated.settle(q)
        results['rotated'].update(score(rotated, paths, q))
        short.settle(q)
        results['one'].update(score(short, paths, q))
        for arm, options in [('live', {}), ('identity', dict(identity=True)),
                             ('cut', dict(cut=True)), ('terminal', dict(cut=True)), ('first', dict(cut=True))]:
            field.settle(q, **options)
            results[arm].update(score(field, paths, q, arm == 'terminal', arm == 'first'))
        # Rotate all three previous questions for the frozen control.
        new = list(QUESTIONS.values())[(list(QUESTIONS).index(name)+1)%3]
        field.settle(new, fixed=fixed)
        results['fixed'].update(score(field, paths, new))
    return dict(seed=row['seed'], arms=results, switches=switches(field, paths))


def report(rows):
    results = defaultdict(Counter)
    for row in rows:
        for arm, counts in row['arms'].items():
            results[arm].update(counts)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, choices=range(189, 261), metavar='189..260')
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    if args.seed is not None:
        row = next(r for r in json.loads(PATHS.read_bytes()) if r['seed'] == args.seed)
        print(json.dumps(assay(row), indent=2))
    else:
        rows = [assay(r) for r in json.loads(PATHS.read_bytes())]
        if args.save:
            args.save.write_text('[\n'+',\n'.join(map(json.dumps, rows))+'\n]\n', encoding='utf8')
        for start in (189, 213, 237):
            group = [r for r in rows if start <= r['seed'] < start+24]
            print(start, json.dumps(report(group)))
            print('Switches', [r['seed'] for r in group if r['switches']])
