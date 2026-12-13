"""Three independent synthetic schools. Run from this directory."""
import json
from pathlib import Path
import numpy as np

def pairs(rng, n):
    def spot(angle, width):
        d = np.arange(12)*np.pi/6 - angle
        return .6*np.exp(-.5*(np.arctan2(np.sin(d),np.cos(d))/width)**2)
    a, b = rng.uniform(-np.pi,np.pi,(2,n,1))
    w = rng.uniform(.26,.55,(n,1))
    clutter = rng.integers(2,size=(n,1))
    strength = rng.uniform(.45,1.1,(n,1))
    before, after = rng.choice([.25,1.],(2,n,1))
    def frame(t, light):
        return (.05 + strength*light*spot(a+t*rng.uniform(-.05,.05,(n,1)),
                w+t*rng.uniform(-.008,.008,(n,1))) +
                clutter*spot(b+t*rng.uniform(-.05,.05,(n,1)),.29))
    return np.stack([frame(0,before),frame(1,after)],1).mean(2), (after>before).ravel()

def train(seed, columns):
    rng = np.random.default_rng(seed)
    weights = rng.normal(0,.1,columns+1)
    for step in range(1200):
        x,y = pairs(rng,128)
        x = np.column_stack(((x[:,-columns:]-.13)*40,np.ones(len(x))))
        p = 1/(1+np.exp(-x@weights))
        weights -= .25*(x.T@(p-y))/len(y)
    return np.r_[weights[:-1]*40,weights[-1]-5.2*sum(weights[:-1])]

test,y = pairs(np.random.default_rng(3117),10000)
results = []
for seed in range(1,4):
    weights = train(seed,2)
    single = train(seed,1)
    misses = np.flatnonzero((test@weights[:2]+weights[2]>0)!=y)
    results.append(dict(seed=seed,weights=weights.tolist(),single=single.tolist(),
        failures=[dict(index=int(i),means=test[i].tolist(),rise=bool(y[i])) for i in misses],
        errors=int(((test@weights[:2]+weights[2]>0)!=y).sum()),
        currentOnlyErrors=int(((test[:,1]*single[0]+single[1]>0)!=y).sum())))
    Path(f'p{seed}.cjs').write_text("""'use strict';
const [past, now, bias] = """+json.dumps(weights.tolist())+""";
const mean = ring => ring.reduce((a,b)=>a+b,0)/ring.length;
module.exports = (previous, current) =>
  past*mean(previous) + now*mean(current) + bias > 0;
""")
print(results)
Path('screen.json').write_text(json.dumps(results,indent=2))
