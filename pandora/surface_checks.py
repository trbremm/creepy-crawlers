"""Seed-paired comparisons and cold transfer checks."""
from pathlib import Path
import json
from .surfaces import np, anatomy, save, direct


def check(folder):
    folder=Path(folder)
    K,F,x,signature=anatomy()
    data=json.loads((folder/"evidence.json").read_bytes())
    if data["anatomy"]!=signature:raise ValueError("Anatomy changed")
    rows=data["rows"]
    for row in rows:
        direct(K,F,np.array(row["mass"]))
        direct(K,F,np.array(row["swapMass"]))
    rng=np.random.default_rng(108572)
    ix=rng.integers(len(rows),size=(10000,len(rows)))
    results={}
    for name in ('fixed','mean','shuffled','swapped','no_cross_term','disconnected_all'):
        delta=np.array([r['readout']['adaptive'][0]-r['readout'][name][0] for r in rows])/128
        results[name]=dict(delta=float(delta.mean()),wins=int(sum(delta>0)),
                           interval=np.quantile(delta[ix].mean(1),[.025,.975]).tolist())
    results['crossover']=sum(r['adaptive']['peak'][0]<r['adaptive']['peak'][1] and
        r['swap']['peak'][0]>r['swap']['peak'][1] for r in rows)
    results['toneGains']={key:np.mean([r[key]['response'] for r in rows],axis=0).tolist()
                          for key in ('adaptive','swap')}
    results['faceMass']=np.mean([F@np.array(r['mass'])/11 for r in rows],axis=0).tolist()
    results['bounds']=sum(r['bounds'] for r in rows)
    save(folder/'checks.json',results)
    print(results)


if __name__=="__main__":
    import sys
    check(sys.argv[1])
