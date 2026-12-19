"""Offline review of two distinct frozen Kraken panels. No controller import."""
import json
from statistics import mean
from .k19_value import ANGLES, ROOT, read, pairs
from .k19_motion import audit


def inputs(r):
    k = r['j']//2
    assert r['wind'] == k%4
    noise = [1 if k & (1 << (j%3)) else -1 for j in range(4)]
    noise[r['wind']] = r['target']
    return [x for x, bit in zip(noise,r['mask'],strict=True) if bit]


def responses(rows):
    table = {}
    for r in rows:
        key = (r['angle'],sum(inputs(r)))
        value = tuple(r[k] for k in ('v','side','first','at','held'))
        if table.setdefault(key,value) != value:
            raise ValueError(f'conflicting response for {key}')
    return table


def score(table, angle, pressure, target):
    _,side,first,at,held = table[angle,pressure]
    full = first==target and held==25
    return (int(side==target), int(full), int(full and at+25<=80))


def omit(rows):
    table = responses(rows)
    for r in rows:
        xs = inputs(r)
        if r['arm']!='live' or len(xs)!=2:
            continue
        def endpoint(x):
            return score(table,r['angle'],x,r['target'])
        both = endpoint(sum(xs))
        one = tuple(map(mean,zip(*map(endpoint,xs))))
        yield r['angle'], sum(xs)==0, both, one


def review():
    gains, motion, comparisons = [], [], []
    for i in range(3):
        data = read('value',i)
        trials = list(pairs(data,read('offset',i)))
        gains.append([sum(t['live'][metric]-t['mean'][metric] for t in trials
                          if t['angle']==angle)
                      for metric,angle in [('direction',0),*(('full',a) for a in ANGLES)]])
        panel = json.loads((ROOT / f'motion{i}.json').read_bytes())
        assert panel['i']==i
        checks = audit(panel)
        def late(axis,mode):
            return mean(r['late'] for r in checks if r['axis']==axis and r['mode']==mode)
        motion.append([late(a,'cross')-late(a,'live') for a in (0,2)])
        comparisons.extend((i,*r) for r in omit(data))
    for skip in [None,0,1,2]:
        body = [i for i in range(3) if i!=skip]
        print('omit',skip, 'placement gains',*[round(float(sum(gains[i][j] for i in body)),4)
              for j in range(4)], 'recovery gains',*[round(mean(motion[i][j] for i in body),6)
              for j in range(2)])
    for a in ANGLES:
        for i in [None,0,1,2,'silent','reinforced']:
            group = [(x,y) for b,angle,z,x,y in comparisons
                     if angle==a and i in (None,b,'silent' if z else 'reinforced')]
            n = len(group)
            print('angle',a,'group',i,'n',n,end=' ')
            for k in range(3):
                x = sum(x[k] for x,y in group)
                y = sum(y[k] for x,y in group)
                print((x,y,round(x-y-.075*n,4)),end=' ')
            print()


if __name__ == '__main__':
    review()
