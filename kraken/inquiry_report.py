"""Paired reports on held-out physical trials. Utility in correct reports."""
import gzip
import json
from pathlib import Path
import numpy as np
import sys


def measure(d):
    rows=d['rows']
    def col(k):return np.array([r[k] for r in rows])
    y=col('label')
    a=col('ask')
    yes=a>=0
    before=col('first')==y
    final=col('report')==y
    alt=col('alternatives')==y[:,None]
    n=len(rows)
    price=d['price']
    counts=[int(sum(a==j)) for j in (0,1)]
    cost=price*sum(counts)
    indices=np.arange(n)
    def utility(mask,ports):return int(np.where(mask,alt[indices,ports],before).sum())-price*int(mask.sum())
    shifts=[utility(np.roll(yes,i),np.roll(a,i)) for i in range(1,n)]
    ports=a[yes]
    matched_shifts=[int(alt[yes][np.arange(len(ports)),np.roll(ports,i)].sum()+before[~yes].sum())-cost
                    for i in range(1,len(ports))]
    near=np.zeros(n,dtype=bool)
    near[col("overlap").argsort()[::-1][:int(yes.sum())]]=True
    best=col("values").argmax(1)
    net=float(final.sum()-cost)
    fixed=[float(alt[:,j].sum()-n*price) for j in (0,1)]
    matched=[utility(yes,j) for j in (0,1)]
    result=dict(seed=d['layout'],n=n,counts=counts,initial=int(before.sum()),correct=int(final.sum()),
        rescued=int((final & ~before).sum()),spoiled=int((~final & before).sum()),
        near=utility(near,best),nearOnly=int((near & ~yes).sum()),
        nearFixed=[utility(near,j) for j in (0,1)],
        forcedBest=utility(np.ones(n,dtype=bool),col('values').argmax(1)),
        singleWithVeto=[utility(col("values")[:,j]>0,j) for j in (0,1)],
        net=net,always=fixed,fixedWhenAsked=matched,swap=utility(yes,1-np.maximum(a,0)),
        portShift95=float(np.percentile(matched_shifts,95)) if matched_shifts else None,
        shift=float(np.mean(shifts)),shift95=float(np.percentile(shifts,95)),
        shiftBest=float(max(shifts)),cut=float(before.sum()-cost),
        errorByQuartile=[int((~before[g]).sum()) for g in np.array_split(col('overlap').argsort()[::-1],4)],
        askByQuartile=[int(yes[g].sum()) for g in np.array_split(col('overlap').argsort()[::-1],4)],
        firstBySource=[int((before & (y==j)).sum()) for j in range(4)],
        labels=np.bincount(y,minlength=4).tolist())
    return result


def summarize(folder):
    results=[]
    for path in sorted(folder.glob('run*.json.gz')):
        d=json.loads(gzip.decompress(path.read_bytes()))
        r=measure(d)
        print(r)
        results.append(r)
    assert len(results)>=3
    (folder/'scores.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':summarize(Path(sys.argv[1]))
