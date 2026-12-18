"""Audit writes offline. Inputs are never sent back to either neural system."""
from pathlib import Path
import numpy as np
from material_report import write,peak
import sys,json



def probe(rest):
    # Two independent copies settled to rest, equal 400 ms loads.
    r=np.tile(rest,(2,1))
    v=r.copy()
    for _ in range(40):
        v+=-np.expm1(-.01/.08)*(np.clip(r+np.array([[.75],[-.75]]),-1,1)-v)
        a=v-r
        r=np.clip(r-np.expm1(-.01/.4)*np.sign(a)*np.maximum(abs(a)-.3,0),-.35,.35)
    return int(np.sum(np.min(abs(r-rest),axis=0)>.02))

def inspect(i,mode):
    base=mode=='parent'
    p=folder/f'{mode}{i}'
    d=json.loads(((Path('kraken/results/material-v1')/f'run{i}.json') if base else p.with_suffix('.json')).read_bytes())
    x=np.fromfile(prior/f'tape{i}.bin' if base else p.with_suffix('.bin'),dtype='<f8').reshape(2800,256)
    rest=np.array(d['rest'])
    blocks=x.reshape(56,50,256)
    # Same values per cell and second. Sorted is deliberately extreme.
    rng=np.random.default_rng(411)
    shuffled=np.concatenate([b[rng.permutation(50)] for b in blocks])
    clustered=np.sort(blocks,axis=1).reshape(x.shape)
    m=write(np.stack([x,shuffled,clustered],axis=1))
    np.testing.assert_allclose(rest,m[0],atol=1e-10)
    tail=x[-400:]
    hot=[]
    for eye in d['eyes']:
        rows=np.array(eye['rows'])[180:]
        counts=np.bincount(rows[:,0,0].astype(int),minlength=256)
        j=int(np.argmax(counts))
        hot.append(dict(seed=eye['seed'],top=j,visits=int(counts[j]),hits=(rows[:,:,1]>.25).sum(0).tolist(),
            laterPeak=peak(tail[:,j]),rest=rest[j],shuffled=m[1,j],clustered=m[2,j]))
    state=d['full'] if base else d['stats'][-1]
    result=dict(mode=mode,layout=i,net=state['net'],meals=state.get('meals',d.get('meals')),
        work=state.get('work'),sat=(abs(m)>=.34999).sum(1).tolist(),
        meanRest=abs(m).mean(1).tolist(),writable=[probe(r) for r in m],peak=peak(tail),
        rms=float(np.sqrt((tail**2).mean())),bias=float(abs(tail.mean(0)).mean()),
        crossing=float(np.mean(tail[:-1]*tail[1:]<0)),sd=float(tail.std(0).mean()),
        weights=np.mean(d['weights'],axis=0).tolist() if not base else None,eyes=hot)
    print(i,mode,result['sat'],result['writable'],np.round([result[k] for k in ['net','rms','bias','crossing','sd']]+result['peak'],3))
    return result

if __name__=='__main__':
    folder,prior=map(Path,sys.argv[1:3])
    out=[inspect(i,k) for i in range(3) for k in ['parent','live','noCredit','readOnly']]
    (folder/'report.json').write_text(json.dumps(out,indent=2)+'\n')
