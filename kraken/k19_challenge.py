"""Audit all reserved choices before isolating the double-opening forks."""
from collections import Counter, defaultdict
from itertools import product
from statistics import mean
from .k19_value import read

FEE = .075


def audit(rows):
    groups = defaultdict(dict)
    masks = {}
    endpoints = {}
    for r in rows:
        s,k,t,f = (r[key] for key in ('shift','k','target','flip'))
        arms = groups[s,k,t,f]
        assert r['arm'] not in arms
        arms[r['arm']] = r
        assert masks.setdefault((s,k),r['mask']) == r['mask']
        assert len(r['mask'])==4 and set(r['mask']) <= {0,1}
        assert r['wind']==k%4
        assert 0 <= r['work80'] <= r['work']
        assert -1 <= r['at'] < 80 and 0 <= r['held'] <= 25
        assert (r['first']==0)==(r['held']==0)
        if r['at']==-1:
            assert r['held']==0
        endpoint = tuple(r[key] for key in ('side','v','at','first','held','work80','work','trace'))
        assert endpoints.setdefault(r['pressure'],endpoint)==endpoint
    assert set(groups)==set(product((-.43,.43),range(8),(-1,1),(-1,1)))
    for (_,k,t,f),arms in groups.items():
        noise = [f*(1 if k & (1<<(j%3)) else -1) for j in range(4)]
        noise[k%4] = t
        xs = [x for x,m in zip(noise,arms['live']['mask']) if m]
        expected = {'live':(sum(xs),len(xs))}
        if len(xs)==2:
            expected.update(oneA=(xs[0],1),oneB=(xs[1],1),zero=(0,2))
        assert {k:(r['pressure'],r['cost']) for k,r in arms.items()}==expected
    return list(groups.values())


def metrics(r):
    full = r['first']==r['target'] and r['held']==25
    return dict(direction=int(r['side']==r['target']),first=int(r['first']==r['target']),
                early=int(full and r['at']+25<=80),full=int(full),
                miss=int(r['at']==-1),cost=r['cost']*FEE,work80=r['work80'],work=r['work'])


def totals(group, names):
    return {key:sum(mean(metrics(g[n])[key] for n in names) for g in group)
            for key in metrics(group[0]['live'])}


def report(name, group):
    if not group:
        print(name,'no doubles')
        return
    print(name,len(group))
    both,one,zero = [totals(group,ns) for ns in [('live',),('oneA','oneB'),('zero',)]]
    for label,r in zip(('both','one','zero'),(both,one,zero)):
        print(label,*(round(v,4) for v in r.values()))
    print('net gains',*(round(both[k]-one[k]-both['cost']+one['cost'],4)
                        for k in ('direction','early','full')))


def main():
    all_doubles = []
    print('arm direction first early full misses fee work80 work104')
    for i in range(3):
        data = read('challenge',i)
        groups = audit(data)
        print(i,'forks',len(data),'openings',dict(Counter(g['live']['cost'] for g in groups)))
        doubles = [g for g in groups if 'zero' in g]
        report(i,doubles)
        all_doubles.extend(doubles)
    report('all',all_doubles)
    for silent in (True,False):
        report('cancel' if silent else 'reinforce',
               [g for g in all_doubles if (g['live']['pressure']==0)==silent])


if __name__ == '__main__':
    main()
