"""Audit gain intervention, keyed by pupil and pressure encounter."""
from collections import defaultdict
from .k19_challenge import audit, metrics, read

GAINS = (1,.125,0,-1)


def paired(data, prior):
    old = audit(prior)
    by = defaultdict(dict)
    for r in data:
        k = tuple(r[x] for x in ('shift','k','target','flip'))
        assert r['gain'] not in by[k]
        by[k][r['gain']] = r
    assert len(by)==len(old)==64
    physical = {}
    for trial in old:
        original = trial['live']
        k = tuple(original[x] for x in ('shift','k','target','flip'))
        forks = by[k]
        assert set(forks)==set(GAINS)
        assert forks[1] == dict(original,gain=1)
        for gain,r in forks.items():
            for field in ('arm','pressure','cost','side','v','wind','mask'):
                assert r[field]==original[field]
            assert 0 <= r['work80'] <= r['work']
            assert -1 <= r['at'] < 80 and 0 <= r['held'] <= 25
            endpoint = tuple(r[x] for x in ('trace','work80','work','at','first','held'))
            assert physical.setdefault(gain*r['v'],endpoint)==endpoint
            if gain==0 and 'zero' in trial:
                assert r['trace']==trial['zero']['trace']
        yield forks


def summarize(rows, gain):
    ref = [metrics(r[1]) for r in rows]
    alt = [metrics(r[gain]) for r in rows]
    out = {k:round(sum(x[k] for x in alt),3) for k in alt[0]}
    for k in ('early','full'):
        delta = [y[k]-x[k] for x,y in zip(ref,alt,strict=True)]
        out[k+'Lost'] = delta.count(-1)
        out[k+'Gained'] = delta.count(1)
    out['wrong'] = sum(r[gain]['first']==-r[gain]['target'] for r in rows)
    out['sooner'] = sum(0<=r[gain]['at']<r[1]['at'] for r in rows)
    return out


if __name__ == '__main__':
    bodies = [list(paired(read('gain',i),read('challenge',i))) for i in range(3)]
    print('cost body n gain',*summarize(bodies[0],1))
    for cost in (2,1,None):
        for i in (0,1,2,None):
            panel = [r for j,b in enumerate(bodies) if i in (None,j)
                     for r in b if cost in (None,r[1]['cost'])]
            for gain in GAINS:
                print(cost,i,len(panel),gain,*summarize(panel,gain).values())
