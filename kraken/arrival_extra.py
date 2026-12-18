"""Compare direct heads, matched control replay, and recurrent rollouts."""
from pathlib import Path
import gzip
import json
import sys
import numpy as np


def analyze(folder):
    def load(arm):
        return [json.loads(gzip.decompress((folder/f'{arm}{i}.json.gz').read_bytes())) for i in range(3)]
    primary, extra = load('pair'), load('extra')
    assert [r['checks'] for r in primary] == [r['checks'] for r in extra]
    samples = sum((x['rows'] for x in primary), [])
    tests = sum((x['rows'] for x in extra), [])
    assert len(samples)==len(tests)==144
    for p,t in zip(samples,tests):
        assert all(p[k]==t[k] for k in ('v','at','source'))
        assert t['live'][-1]==p['dx'][1]
        assert t['forecasts']['ringrollout']==[p['forecasts'][0]['learned'][k] for k in (0,1,3,7)]
    src = np.array([s['source'] for s in samples])
    gap = abs(src[:,None]-np.arange(8))
    gap = np.minimum(gap, 8-gap)
    maps = {}
    for mode in ('live', 'replay'):
        deltas = np.array([t[mode] for t in tests])
        for epsilon in (1e-9,.001,.01):
            hits = abs(deltas)>epsilon
            first = np.where(hits.any(1),2+2*hits.argmax(1),22)
            maps[mode+str(epsilon)] = dict(
                firstCounts=[int(((first==2)&(gap==d)).sum()) for d in range(5)],
                missed=int((first==22).sum()),
                hist=[[[int((first[src==i,j]==t).sum()) for t in range(2,23,2)] for j in range(8)] for i in range(8)])
            print(mode,epsilon,maps[mode+str(epsilon)]['firstCounts'],maps[mode+str(epsilon)]['missed'])
    scores=[]
    for arm,mask in [('source',gap==0), ('near',gap==1), ('far',gap>=2), ('others',gap>0)]:
        for i,h in enumerate((1,2,4,8)):
            y=np.array([p['dx'][h] for p in samples])
            forecasts={m:np.array([t['forecasts'][m][i] for t in tests]) for m in tests[0]['forecasts']}
            forecasts['persistence']=np.array([p['dx'][0] for p in samples])
            forecasts['zero']=np.zeros_like(y)
            errors={k:((f-y)[mask]**2).reshape(3,-1).mean(1).tolist() for k,f in forecasts.items()}
            means={k:float(np.mean(v)) for k,v in errors.items()}
            scores.append(dict(arm=arm,ms=h*20,perSeed=errors,mean=means))
            print(arm,h,*[f'{means[k]:.5g}' for k in ['persistence','ringdirect','ringrollout','fulldirect','fullrollout','wrongdirect']])
    (folder/'comparison.json').write_text(json.dumps(dict(maps=maps,scores=scores),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    analyze(Path(sys.argv[1]))
