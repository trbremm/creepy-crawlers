"""Calibrate apertures on a separate all-port world. Only the fixture transfers."""
import gzip
import json
from itertools import combinations
from pathlib import Path
import numpy as np
import subprocess
import sys

folder=Path('kraken/results/inquiry-screen')
folder.mkdir(exist_ok=True,parents=True)
path=folder/'observe.json.gz'
if '--record' in sys.argv:
    path.write_bytes(gzip.compress(subprocess.check_output(['node','kraken/inquiry_screen.mjs']),mtime=0))
data=np.array(json.loads(gzip.decompress(path.read_bytes())))


def evaluate(d,targets,ports):
    a=d[np.isin(d[:,0],targets)]
    y=np.searchsorted(targets,a[:,0])
    x=a[:,np.array(ports)+[1,1,9,9]]
    mu=np.array([x[y==j].mean(0) for j in range(4)])
    v=np.array([x[y==j].var(0) for j in range(4)])
    L=(x[:,None,:]-mu)**2/(36+v)
    init=L[:,:,:2].sum(2)
    order=init.argsort(1)
    first=order[:,0]
    nextact=(init[:,:,None]+L[:,:,2:]).argmin(1)
    good=(nextact==y[:,None]).astype(float)-(first==y)[:,None]
    # Compare one fixed sensor with the ability to specialize by answer pair.
    groups=first*4+order[:,1]
    margins=np.bincount(groups,weights=good[:,0]-good[:,1],minlength=16)/len(y)
    return [float(min(margins.clip(min=0).sum(),-margins.clip(max=0).sum())),
            float(np.mean(first==y)),*np.mean(good,0).tolist()]


rows=[]
for targets in combinations(range(8),4):
    sensors=sorted(set(range(8))-set(targets))
    for early in combinations(sensors,2):
        ports=early+tuple(i for i in sensors if i not in early)
        scores=[evaluate(chunk,targets,ports) for chunk in np.split(data,2)]
        rows.append(dict(targets=targets,ports=ports,scores=scores,key=min(s[0] for s in scores)))
rows.sort(key=lambda r:-r['key'])
(folder/'placements.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows[:4]:print(r)
