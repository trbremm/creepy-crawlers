"""Run here. Reproduce the original synthetic pairs, retaining their columns."""
import json
from pathlib import Path
import numpy as np

def pairs(seed,n,drift=.05):
    rng=np.random.default_rng(seed)
    def spot(angle,width):
        d=np.arange(12)*np.pi/6-angle
        return .6*np.exp(-.5*(np.arctan2(np.sin(d),np.cos(d))/width)**2)
    a,b=rng.uniform(-np.pi,np.pi,(2,n,1))
    w=rng.uniform(.26,.55,(n,1))
    clutter=rng.integers(2,size=(n,1))
    strength=rng.uniform(.45,1.1,(n,1))
    before,after=rng.choice([.25,1.],(2,n,1))
    def frame(t,light):
        return (.05+strength*light*spot(a+t*rng.uniform(-drift,drift,(n,1)),
                w+t*rng.uniform(-.008,.008,(n,1)))+
                clutter*spot(b+t*rng.uniform(-drift,drift,(n,1)),.29))
    return frame(0,before),frame(1,after),np.sign(after-before).ravel(),a.ravel()

p,q,y,_=pairs(3117,10000)
x=np.column_stack([p.mean(1),q.mean(1)])
rise=x[7073,1]-x[7073,0]
results=[]
for row in json.loads(Path('../retina/screen.json').read_text()):
    a,b,c=row['weights']
    assert np.allclose(x[7073],row['failures'][0]['means'])
    assert np.flatnonzero((x@[a,b]+c>0)!=(y>0)).tolist()==[f['index'] for f in row['failures']]
    def score(past):
        hits=x@[past,b]+c>0
        grid=np.arange(50,251)/1000
        accepted=grid[past*grid+b*(grid+rise)+c>0]
        return dict(count=len(accepted),last=float(accepted[-1]) if len(accepted) else None,
                    misses=int(sum(~hits&(y>0))),extras=int(sum(hits&(y<=0))))
    results.append(dict(seed=row['seed'],rise=rise,original=score(a),tied=score(-b)))
print(results)
Path('background.json').write_text(json.dumps(results,indent=2))

# Shared local regression onto the actual change in target intensity,
# using absolute difference and its square. Learn write from vector length.
axes=np.exp(1j*np.arange(12)*np.pi/6)
for seed in range(1,4):
    p,q,y,a=pairs(500+seed,20000,.012)
    d=np.abs(q-p)
    target=np.maximum(0,(q-p)*y[:,None])
    w=np.linalg.lstsq(np.stack([d,d*d],2).reshape(-1,2),target.ravel(),rcond=None)[0]
    length=np.abs((w[0]*d+w[1]*d*d)@axes)
    order=length.argsort()
    errors=np.cumsum(np.where(y[order]==0,-1,1))
    k=errors.argmin()
    gate=float(length[order[k:k+2]].mean())
    print(seed,w,gate)
    Path(f'b{seed}.json').write_text(json.dumps(dict(local=w.tolist(),gate=gate)))
p,q,y,a=pairs(77231,10000,.012)
Path('pairs.json').write_text(json.dumps([p.tolist(),q.tolist(),y.tolist(),a.tolist()]))
