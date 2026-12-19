"""Audit how many elapsed ticks a 25-tick hold needs. No controller changes."""
import json
from pathlib import Path


def audit(folder):
    arms = ('live', 'cut', 'replay')
    bodies = []
    for i in range(3):
        short, full = [json.loads((folder / f'{key}{i}.json').read_bytes())
                       for key in ('reaches', 'extended')]
        assert short['cases'] == full['cases']
        assert len(short['rows']) == len(full['rows']) == 48
        assert {(r['arm'], r['j']) for r in short['rows']} == {
            (a, j) for a in arms for j in range(16)}
        for a, b in zip(short['rows'], full['rows']):
            assert 0 <= b['at'] < 80 and 0 <= b['held'] <= 25
            assert a == dict(b, held=min(b['held'], 80-b['at']))
        bodies.append(full['rows'])
    curves = {}
    for tick in range(105):
        counts = [[sum(r['first'] == r['target'] and r['held'] == 25
                       and r['at']+25 <= tick for r in rows if r['arm'] == arm)
                   for arm in arms] for rows in bodies]
        total = list(map(sum, zip(*counts)))
        if not curves or counts != last:
            curves[tick] = dict(total=total, bodies=counts)
        last = counts
    return dict(columns=arms, unit='elapsed ticks', changes=curves)


if __name__ == '__main__':
    print(json.dumps(audit(Path(__file__).parent / 'results' / 'moire-v1'), indent=2))
