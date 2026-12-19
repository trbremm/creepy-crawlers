"""Evaluate placement at fixed per-trial listening cost, including silent trials."""
import json
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).parent / 'results' / 'k19'
ANGLES = (-.08, 0, .08)
SHIFTS = (-.4, .4)


def read(name, body):
    path = ROOT / f'{name}{body}.jsonl'
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def key(row):
    return row['angle'], row['shift'], row['j']


def outcomes(row):
    t = row['target']
    good = row['first'] == t
    full = good and row['held'] == 25
    return dict(direction=row['side'] == t, first=good, full=full,
                early=full and row['at']+25 <= 80, zero=row['v'] == 0,
                informative=bool(row['mask'][row['wind']]))


def pairs(rows, original):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    old = {key(r): r for r in original if r['arm'] == 'live'}
    assert set(groups) == set(old) == set(product(ANGLES, SHIFTS, range(16)))
    for k, trials in groups.items():
        live = old[k]
        assert [r for r in trials if r['arm'] == 'live'] == [live]
        cost = sum(live['mask'])
        allowed = {m for m in product((0,1), repeat=4) if sum(m) == cost}
        assert len(trials) == len(allowed) and {tuple(r['mask']) for r in trials} == allowed
        for r in trials:
            assert r['wind'] == live['wind'] and r['target'] == live['target']
        choices = [outcomes(r) for r in trials]
        observed = outcomes(live)
        expected = {f: Fraction(sum(c[f] for c in choices), len(choices)) for f in observed}
        yield dict(angle=k[0], shift=k[1], j=k[2], cost=cost, live=observed,
                   mean=expected, n=len(trials))


def report(rows):
    assert rows
    result = dict(n=len(rows), forks=sum(r['n'] for r in rows),
                  openings=sum(r['cost'] for r in rows))
    for f in rows[0]['live']:
        actual = sum(r['live'][f] for r in rows)
        expected = sum(r['mean'][f] for r in rows)
        result[f] = [actual, str(expected), str(actual-expected)]
    # Count both hidden signs as one pair before comparing improvements.
    for f in ('direction','full','early'):
        delta = defaultdict(Fraction)
        for r in rows:
            delta[r['body'],r['shift'],r['j']//2] += r['live'][f]-r['mean'][f]
        assert len(delta)*2 == len(rows)
        result[f+'_pairs'] = [sum((d>0)-(d<0) == s for d in delta.values()) for s in (1,0,-1)]
    return result


def summarize():
    rows = [dict(r,body=i) for i in range(3)
            for r in pairs(read('value',i),read('offset',i))]
    by_angle = {}
    for angle in ANGLES:
        a = [r for r in rows if r['angle'] == angle]
        by_angle[angle] = dict(all=report(a),
            phase=[report([r for r in a if r['shift'] == s]) for s in SHIFTS],
            pupil_phase=[report([r for r in a if r['body'] == i and r['shift'] == s])
                         for i in range(3) for s in SHIFTS],
            spend={n: report([r for r in a if r['cost'] == n])
                   for n in sorted(set(r['cost'] for r in a))})
    return by_angle


if __name__ == '__main__':
    print(json.dumps(summarize(), indent=2))
