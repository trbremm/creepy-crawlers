"""Offline receiver design. No label, score or decision enters the tissue."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import mean
import sys

from . import interpreter, trace_flow


def panel(depth):
    """One shared order bit per level, least significant at the leaf pairs."""
    joins = interpreter.load()['joins']
    n = 1 << depth
    names = tuple([f'sign{i}' for i in range(n)] + [f'order{i}' for i in range(depth)])
    last = []
    for x in range(1 << len(names)):
        bits = [(x >> i) & 1 for i in range(n)]
        layer = [trace_flow.summarize([(0, 2*b-1)]) for b in bits]
        address = x >> n
        for i in range(depth):
            word = 'append' if address & (1 << i) else 'prepend'
            layer = [trace_flow.signatures(joins, a, b)[word]
                     for a, b in zip(layer[::2], layer[1::2])]
        result, = layer
        if result.moments() != (n, 2*sum(bits)-n, n) or result.last != 2*bits[address]-1:
            raise AssertionError('Join no longer implements the stated two questions')
        last.append(int(result.last > 0))
    return names, tuple(last)


def audit(flow, depth):
    names, values = panel(depth)
    w, _ = flow.spectrum(values)
    orders = Counter()
    for mask, coefficient in enumerate(w):
        if coefficient:
            orders[mask.bit_count()] += coefficient**2
    report = dict(cases=len(values), power={k: v/len(values)**2 for k, v in orders.items()})
    for method in ('single', 'lookahead'):
        cost, tree = flow.plan(names, values, method)
        reads = []
        for x, expected in enumerate(values):
            seen = []
            def ask(name):
                seen.append(name)
                return (x >> names.index(name)) & 1
            if flow.route(tree, ask) != expected:
                raise AssertionError('Wrong downstream answer')
            reads.append(len(seen))
        if mean(reads) != cost:
            raise AssertionError('Wrong read cost')
        report[method] = dict(first=tree[0], reads=cost)
    return report


def accuracy(row, site, split):
    """Fit polarity separately per detector. Equal prior for the two sources."""
    a, b = row['fit']
    sign = 1 if a[site] >= b[site] else -1
    a, b = row[split]
    return .5 + sign*(a[site]-b[site])/512


def last_accuracy(probabilities):
    """Independent bit channels and uniform independent leaf signs.

    A wrong address selects a different leaf, matching by chance half the time.
    """
    from math import prod
    return (1 + prod(probabilities))/2


def repair(pair):
    """Move just one of two late readers upstream, at equal read count."""
    def score(early, split):
        return last_accuracy(accuracy(row, int(i != early), split)
                             for i, row in enumerate(pair))
    chosen = max(range(2), key=lambda i: score(i, 'fit'))
    sites = [max(range(2), key=lambda i: accuracy(r, i, 'fit')) for r in pair]
    return dict(local=last_accuracy(accuracy(r, i, 'test') for r, i in zip(pair, sites)),
                late=score(None, 'test'), first=score(0, 'test'),
                second=score(1, 'test'), adaptive=score(chosen, 'test'),
                both=last_accuracy(accuracy(r, 0, 'test') for r in pair))


def bench():
    rows = json.loads(Path(__file__).with_name('river_probes.json').read_bytes())
    pairs = {}
    for row in rows:
        pairs.setdefault((row['seed'], row['position']), {})[row['history']] = row
    result = {}
    for label, group in [('all', pairs.values()),
                         ('131-136', [p for (seed, _), p in pairs.items() if seed >= 131])]:
        trials = [repair((p['balanced'], p['reverse'])) for p in group]
        scores = {k: mean(t[k] for t in trials) for k in trials[0]}
        result[label] = dict(placements=len(trials), two_levels=scores)
        result[label]['adaptive_vs_second'] = Counter(
            'win' if t['adaptive'] > t['second'] else
            'loss' if t['adaptive'] < t['second'] else 'tie' for t in trials)
    for high in (True, False):
        group = [r for r in rows if (r['fit'][1][1] > 128) == high]
        result['B_majority' if high else 'B_other'] = dict(
            rows=len(group), early=mean(accuracy(r, 0, 'test') for r in group),
            late=mean(accuracy(r, 1, 'test') for r in group))
    for i, site in enumerate(('early', 'late')):
        ps = [accuracy(r, i, 'test') for r in rows]
        result[site] = dict(source=mean(ps), last=[mean(last_accuracy([p]*d) for p in ps)
                                                  for d in (1, 2, 3)])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--school', type=Path, help='trusted Chomsky checkout for Walsh audit')
    args = parser.parse_args()
    report = bench()
    if args.school:
        sys.path.insert(0, str(args.school.resolve()))
        from chomsky import flow
        report['grammar'] = [audit(flow, d) for d in (1, 2, 3)]
    print(json.dumps(report, indent=2))
