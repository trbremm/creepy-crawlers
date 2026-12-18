"""Paired disturbance effects, separated by source distance and forecast origin."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def score(rows, start, h, mask):
    y = np.array([r['dx'][start+h] for r in rows])[mask]
    pers = np.array([r['dx'][start] for r in rows])[mask]
    def mse(f):
        return float(np.mean((f-y)**2))
    predictions = {m:np.array([r['forecasts'][start][m][h-1] for r in rows])[mask]
                   for m in ['learned', 'local', 'wrong']}
    return dict(n=len(y), targetRMS=float(np.sqrt(np.mean(y*y))),
                persistence=mse(pers), zero=mse(0),
                **{m:mse(f) for m,f in predictions.items()})


def analyze(folder):
    runs = [json.loads(gzip.decompress((folder/f'pair{i}.json.gz').read_bytes())) for i in range(3)]
    rows = sum((x['rows'] for x in runs), [])
    source = np.array([r['source'] for r in rows])
    gap = abs(source[:,None]-np.arange(8))
    gap = np.minimum(gap, 8-gap)
    maps = {}
    for key in rows[0]['arrivals']:
        data = np.array([r['arrivals'][key] for r in rows], dtype=float)
        maps[key] = []
        for i in range(8):
            cells = []
            for col in data[source==i].T:
                v = col[np.isfinite(col)]
                cells.append(dict(seen=len(v), median=float(np.median(v)) if len(v) else None,
                                  times={int(t):int(sum(v==t)) for t in np.unique(v)}))
            maps[key].append(cells)
    scores = []
    for arm, mask in [('source',gap==0), ('near',gap==1), ('far',gap>=2), ('others',gap>0)]:
        for start in [0,1]:
            for h in [1,2,4,8]:
                d = score(rows,start,h,mask)
                per = [score(run['rows'],start,h,m) for run,m in zip(runs,np.split(mask,3))]
                scores.append(dict(arm=arm, origin=start*20, horizon=h*20, pooled=d, perSeed=per))
    result = dict(maps=maps,scores=scores)
    (folder/'report.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for key,grid in maps.items():
        data = np.array([r['arrivals'][key] for r in rows],dtype=float)
        print(key, 'by hop, first sample hits', [int((data[gap==i]<=20).sum()) for i in range(5)])
    for d in scores:
        t=d['pooled']
        print(d['arm'],d['origin'],d['horizon'],*[f'{t[k]:.4g}' for k in ('targetRMS','persistence','learned','local','wrong')],
              sum(p['learned']<min(p['persistence'],p['wrong']) for p in d['perSeed']))


if __name__ == '__main__':
    analyze(Path(sys.argv[1]))
