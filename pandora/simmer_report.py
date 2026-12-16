"""Descriptive comparisons, one paired score per family and treatment."""
from pathlib import Path
import numpy as np
import sys
import json


def report(path):
    out={}
    base=np.load(path/'0.npz')['lengths'][:,0]
    out['pulls']=int(base.sum())
    out['distinct']=len(np.unique(base,axis=0))
    for k in (0,8,24,48,96):
        d=np.load(path/f'{k}.npz')
        text=d['lengths']
        rest=d['rest']
        row=dict(mean_marks=text.sum(2).mean(0).tolist(),
                 gap=float(abs(rest[:,0]-rest[:,1]).mean()),
                 rebent_changed=int((text[:,0]!=text[:,1]).any(1).sum()),
                 cut_changed=int((text[:,0]!=text[:,2]).any(1).sum()),
                 jammed=d['jammed'].sum(0).flatten().tolist())
        if k:
            z=np.load(path/f'reset-{k}.npz')
            row.update(reset_changed=int((text[:,0]!=z['lengths']).any(1).sum()),
                       reset_jams=int(z['jammed'].sum()),resets=int(z['resets'].sum()),
                       reset_subjects=int((z['resets']>0).sum()))
        out[k]=row
    log=path/'obstruction.npz'
    if not log.exists():
        log=path/'recheck'/'obstruction.npz'
    age,blocked=np.load(log)['log'].transpose(1,0,2)
    out['blocked_at_reset']=int(blocked[age==0].sum())
    out['blocked_at_end']=int(blocked[-1].sum())
    for name in ('live','child'):
        data=json.loads((path/f'{name}.json').read_bytes())
        mm=np.array([data['scores'][str(i)]['mm'] for i in range(len(data['scores']))]).reshape(-1,5)
        out[name]=dict(order=['keep','reset','yoke','empty','cut'],mm=mm.mean(0).tolist(),
                       reset_beats_yoke=int((mm[:,1]>mm[:,2]).sum()),pairs=mm.tolist())
    (path/'summary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    return out


if __name__=='__main__':
    report(Path(sys.argv[1]))

