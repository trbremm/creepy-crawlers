"""Weight only audited physical responses by their original exposure counts."""
from itertools import product
from math import isclose
from .k19_gain import paired, read

ANGLES = (-.08,0,.08)
GAINS = (1,.125)


def audit(data,prior):
    responses = {(r['angle'],r['gain'],r['pressure']):r for r in data}
    assert len(data)==30 and set(responses)==set(product(ANGLES,GAINS,range(-2,3)))
    for r in data:
        assert len(r['effort'])==104 and all(x>=0 for x in r['effort'])
        assert isclose(sum(r['effort']),r['work'])
        assert isclose(sum(r['effort'][:80]),r['work80'])
    for trial in prior:
        for gain in GAINS:
            old = trial[gain]
            new = responses[0,gain,old['pressure']]
            assert all(old[k]==new[k] for k in ('trace','work','at','first','held','side','v'))
    return responses


def panel(i):
    prior = list(paired(read('gain',i),read('challenge',i)))
    responses = audit(read('window',i),prior)
    for angle in ANGLES:
        for trial in prior:
            original = trial[1]
            a,b = (responses[angle,g,original['pressure']] for g in GAINS)
            yield angle,i,original['target'],a,b


def win(row,t,deadline=104):
    return int(row['first']==t and row['held']==25 and 0<=row['at']<=deadline-25)


def score(rows):
    assert all(a['at']>=0 and b['at']>=0 for t,a,b in rows), 'miss requires separate analysis'
    result = []
    for limit in (79,80,81,104):
        x = [win(a,t,limit) for t,a,b in rows]
        y = [win(b,t,limit) for t,a,b in rows]
        result.append((sum(x),sum(y),sum(i>j for i,j in zip(x,y)),sum(j>i for i,j in zip(x,y))))
    for arm in (1,2):
        through = after = common = 0
        for r in rows:
            a = r[arm]
            e = a['effort']
            through += sum(e[:a['at']+1])
            after += sum(e[a['at']+1:])
            common += sum(e[:min(r[1]['at'],r[2]['at'])])
        result.append(tuple(round(n,2) for n in (through,after,common)))
    return result


if __name__ == '__main__':
    data = [r for i in range(3) for r in panel(i)]
    print('angle body (original weak lost gained) x 79,80,81,full then (through after common) x original,weak')
    for a in ANGLES:
        for i in (0,1,2,None):
            print(a,i,*score([(t,x,y) for b,j,t,x,y in data if b==a and i in (None,j)]))
