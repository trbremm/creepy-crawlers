"""Audit first contact and both hold windows. Run from repository root."""
import json
from pathlib import Path
from collections import Counter

ARMS = ('live', 'cut', 'replay')
ANGLES = (-.08, 0, .08)
SHIFTS = (-.4, .4)


def score(rows):
    counts = Counter()
    for r in rows:
        counts['n'] += 1
        counts['opened'] += sum(r['mask'])
        counts['direction'] += r['side'] == r['target']
        at, held = r['at'], r['held']
        assert -1 <= at < 80 and 0 <= held <= 25
        assert (r['first'] == 0) == (held == 0)
        if at == -1:
            assert held == 0
            counts['miss'] += 1
        elif not r['first']:
            counts['tie'] += 1
        elif r['first'] != r['target']:
            counts['wrong'] += 1
        else:
            counts['first'] += 1
            if held == 25:
                counts['full'] += 1
                counts['early' if at + held <= 80 else 'late'] += 1
            else:
                counts['lost'] += 1
    assert sum(counts[k] for k in ('wrong','first','tie','miss')) == counts['n']
    assert counts['first'] == counts['lost'] + counts['early'] + counts['late']
    return counts


def audit(rows):
    by = {(r['shift'], r['angle'], r['arm'], r['j']): r for r in rows}
    assert len(by) == len(rows) == 288
    for shift in SHIFTS:
        for angle in ANGLES:
            for j in range(16):
                for arm in ARMS:
                    r = by[shift, angle, arm, j]
                    assert r['target'] == (-1, 1)[j % 2]
                    assert r['wind'] == (5*(j//2)) % 4
                    assert len(r['mask']) == 4 and set(r['mask']) <= {0, 1}
                    assert r['mask'] == by[shift, angle, arm, j ^ 1]['mask']
                    for key in ('mask','side','v'):
                        assert r[key] == by[shift, 0, arm, j][key]
                    if arm == 'replay':
                        assert r['mask'] == by[shift, angle, 'live', (j+2)%16]['mask']
    score(rows)


def report():
    fields = 'n opened direction first wrong tie miss early late lost full'.split()
    print('body shift angle arm', *fields)
    rows = []
    for i in range(3):
        part = [json.loads(line) for line in Path(
            f'kraken/results/k19/offset{i}.jsonl').read_text().splitlines()]
        audit(part)
        rows.extend(dict(r, body=i) for r in part)
    for body, shift in [(None,None), *((None,s) for s in SHIFTS), *((i,None) for i in range(3))]:
        for angle in ANGLES:
            for arm in ARMS:
                c = score(r for r in rows if r['angle'] == angle and r['arm'] == arm
                          and (body is None or r['body'] == body)
                          and (shift is None or r['shift'] == shift))
                print('*' if body is None else body, shift or '*', angle, arm,
                      *(c[f] for f in fields))


def silence():
    """Compare opposite rotations within each pupil and pressure encounter."""
    counts = Counter()
    for i in range(3):
        part = [json.loads(line) for line in Path(
            f'kraken/results/k19/offset{i}.jsonl').read_text().splitlines()]
        by = {(r['shift'], r['angle'], r['j']): r for r in part if r['arm']=='live'}
        for s in SHIFTS:
            for j in range(16):
                a, b = [by[s,x,j] for x in (-.08,.08)]
                key = 'signal' if a['v'] else 'cancel' if sum(a['mask']) else 'closed'
                counts[key] += 1
                counts[key+' changed'] += a['first'] != b['first']
                counts[key+' minus'] += a['first'] == a['target']
                counts[key+' plus'] += b['first'] == b['target']
    print(dict(counts))


if __name__ == '__main__':
    report()
    silence()
