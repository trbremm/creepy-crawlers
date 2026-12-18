"""External diagnostic on paired Kraken measurements. No live animal access."""
from itertools import combinations
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / 'results/arrival-v1/held.json'
OUT = HERE / 'results/voronoi-v1'


def decide(sites, x):
    d2 = ((sites-x)**2).sum(1)
    i = int(d2.argmin())
    sep = np.linalg.norm(sites-sites[i], axis=1)
    candidates = [j for j in range(len(sites)) if j != i]
    distances = {j: (d2[j]-d2[i])/(2*sep[j]) if sep[j] else 0. for j in candidates}
    j = min(distances, key=distances.get)
    return i, j, float(distances[j]), d2


def trials(fold):
    # Positive responses in mrad/s. Training used negative kicks and a sign flip.
    train = np.array(fold['train'])*1000
    test = np.array(fold['test'])*1000
    for src in combinations(range(8),4):
        sensors = sorted(set(range(8))-set(src))
        for seen in combinations(sensors,2):
            left = sorted(set(sensors)-set(seen))
            sites = train[list(src)][:,list(seen)]
            expect = train[list(src)][:,left]
            fixed = int(expect.var(0).argmax())
            for t,world in enumerate(test):
                for actual,s in enumerate(src):
                    x = world[s,list(seen)]
                    i,j,margin,d2 = decide(sites,x)
                    q = int(abs(expect[i]-expect[j]).argmax())
                    strong = int(abs(expect[i]).argmax())
                    # No value from either new channel is available until here.
                    losses = d2[:,None]+(expect-world[s,left])**2
                    after = losses.argmin(0)
                    assert not set(src).intersection(seen+tuple(left))
                    def hit(a):
                        return int(a==actual)
                    sham = np.mean([hit((d2+(expect[:,q]-world[z,left[q]])**2).argmin()) for z in src])
                    yield dict(ms=fold['ms'],held=fold['held'],t=t,src=src,seen=seen,left=left,
                        actual=s,first=src[i],rival=src[j],margin=margin,ask=left[q],
                        contrast=float(abs(expect[i,q]-expect[j,q])),answer=src[after[q]],
                        other=src[after[1-q]],before=hit(i),targeted=hit(after[q]),
                        random=float(np.mean(after==actual)),strong=hit(after[strong]),
                        fixed=hit(after[fixed]),sham=float(sham),all=hit((losses.sum(1)-d2).argmin()))


def summary(rows):
    results={}
    for key in ('targeted','random','strong','fixed','sham','all'):
        old=np.array([r['before'] for r in rows])
        new=np.array([r[key] for r in rows])
        results[key]=dict(correct=float(sum(new)),rescued=float((new*(1-old)).sum()),
                          spoiled=float((old*(1-new)).sum()),net=float((new-old).sum()))
    return dict(n=len(rows),before=int(old.sum()),**results)


def later(rows,folds):
    counts=[]
    for f in folds:
        train=np.array(f['train'])*1000
        test=np.array(f['test'])*1000
        base=next(q for q in folds if q['ms']==20)
        early=np.array(base['train'])*1000
        observations=np.array(base['test'])*1000
        for group,sl in [('near',rows[:840]),('far',rows[-840:]),('all',rows)]:
            gains=[]
            for r in sl:
                s=r['actual']
                j=r['ask']
                src=list(r['src'])
                seen=list(r['seen'])
                x=observations[r['t'],s,seen]
                d=((early[src][:,seen]-x)**2).sum(1)
                val=test[r['t'],s,j]
                new=src[int((d+(train[src,j]-val)**2).argmin())]
                if f['ms']==20:assert new==r['answer']
                gains.append(int(new==s)-r['before'])
            counts.append(dict(group=group,at=f['ms'],n=len(sl),net=sum(gains),
                               rescued=gains.count(1),spoiled=gains.count(-1)))
    return counts


def analyze(data):
    out=[]
    for f in data:
        rows=list(trials(f))
        np.random.default_rng(362).shuffle(rows)  # break equal margins without sorting by label
        rows.sort(key=lambda r:r['margin'])
        n=len(rows)//4
        assert n==840
        report=dict(ms=f['ms'],held=f['held'],overall=summary(rows),
                    quartiles=[summary(rows[k*n:(k+1)*n]) for k in range(4)])
        if f['ms']==20:
            report['wait']=later(rows,[q for q in data if q['held']==f['held']])
        out.append(report)
    return out


if __name__=='__main__':
    data=json.loads(DATA.read_bytes())
    reports=analyze(data)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'scores.json').write_text(json.dumps(reports,indent=2)+'\n')
    for ms in (20,40,80,160):
        subset=[r for r in reports if r['ms']==ms]
        for k in (-1,0,1,2,3):
            sets=[r['overall'] if k<0 else r['quartiles'][k] for r in subset]
            print(ms,k,sum(d['before'] for d in sets),*[sum(d[key]['net'] for d in sets)
                  for key in ('targeted','random','strong','fixed','sham','all')],
                  'by layout',[d['targeted']['net'] for d in sets])
