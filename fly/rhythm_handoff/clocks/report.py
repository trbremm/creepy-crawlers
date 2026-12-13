"""Aggregate matched episodes. Each episode is one case, regardless of relay count."""
import json, numpy as np
from pathlib import Path

def report(filename,selection):
    rows=json.loads(Path(filename).read_text())
    rows=[r for r in rows if selection(r['case'])]
    out={}
    for arm,n in dict.fromkeys((r['arm'],r['seed']) for r in rows):
        block=[r for r in rows if r['arm']==arm and r['seed']==n]
        scores=np.array([[r[f's{k}'] for k in (1,2,3)] for r in block])
        avg=scores.mean((0,1))
        swaps=((scores[:,:,2]>scores[:,:,3]).sum(1)>=2).sum()
        out[arm+str(n)]=dict(rms=float(np.sqrt(avg[0])),early=float(np.sqrt(avg[1])),late=float(np.sqrt(avg[2])),
            choice=float(avg[4]),swaps=int(swaps),n=len(block),
            **{key:np.mean([r[key] for r in block],axis=0).tolist() for key in ['age','interval','changes','stale','different']})
    return out

if __name__=='__main__':
    results=dict(common=report('results.json',lambda k:k!='independent'),
                 independent=report('results.json',lambda k:k=='independent'),
                 aligned=report('transfer.json',lambda k:k.endswith('aligned')),
                 irregular=report('transfer.json',lambda k:k.endswith('jitter')))
    for name,rows in results.items():
        print(name)
        for arm,r in rows.items():
            if name=='independent' and not arm.startswith(('sync','learned','four')):continue
            print(arm,'%.3f %.1f %d'%(r['rms'],100*r['choice'],r['swaps']),np.round(r['age'],2) if arm.startswith('learned') else '')
    Path('summary.json').write_text(json.dumps(results,indent=1))
