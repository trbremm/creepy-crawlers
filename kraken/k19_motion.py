"""Audit mirrored perturbations on the frozen free swimmers."""
import json
from pathlib import Path
from statistics import mean
from math import dist, isclose, remainder, tau

ROOT = Path(__file__).parent / 'results' / 'k19'


def check(row, ticks):
    trace = row['trace']
    assert len(trace) == ticks and row['score']['meals'] == 0
    assert isclose(sum(t[3] for t in trace), row['score']['work'])


def measure(row, base):
    errors = [dist(a[:2], b[:2]) for a,b in zip(row['trace'], base['trace'], strict=True)]
    angles = [abs(remainder(a[2]-b[2],tau)) for a,b in zip(row['trace'],base['trace'],strict=True)]
    return dict(late=mean(errors[-60:]), end=errors[-1], angle=mean(angles[-60:]),
                path=row['score']['path'], work=row['score']['work'], net=row['score']['net'])


def audit(d):
    assert d['warm']==180 and d['ticks']==240
    base = d['base']
    check(base,240)
    assert [(p['axis'],p['impulse']) for p in d['panels']] == [(0,.30),(2,.65)]
    rows = []
    for p in d['panels']:
        for name in ('live','cross','neutral'):
            assert len(p[name]) == 2
            for j,r in enumerate(p[name]):
                check(r,240)
                target = base if name=='neutral' else p['live'][1-j if name=='cross' else j]
                assert r['hash']==target['hash']
                rows.append(dict(body=d['i'],axis=p['axis'],mode=name,sign=2*j-1,
                                 **measure(r,base)))
    return rows


def summary():
    rows = []
    for i in range(3):
        data = json.loads((ROOT / f'motion{i}.json').read_bytes())
        assert data['i']==i
        rows.extend(audit(data))
    fields = ('late','end','angle','path','work','net')
    print('axis body arm',*fields)
    for axis in (0,2):
        for body in (0,1,2,'all'):
            for mode in ('live','cross','neutral'):
                group = [r for r in rows if r['axis']==axis and r['mode']==mode
                         and body in (r['body'],'all')]
                print(axis,body,mode,*(round(mean(r[k] for r in group),6) for k in fields))


if __name__ == '__main__':
    summary()
