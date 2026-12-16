"""Frozen spatial replay. Run from repository root."""
from pathlib import Path
import json
import numpy as np
import torch
from latch import Ring, PT, lib

def save(name, obj):
    p = Path(__file__).parent / 'results' / (name+'.json')
    for i in range(1000):
        try:
            with (p if not i else p.with_stem(name+str(i))).open('x') as f:
                json.dump(obj, f, indent=1)
            return
        except FileExistsError:
            continue
    raise FileExistsError(name)

def add(a,b,seed):
    st=PT.Strip([None,lib.load(f'sum_avg_s{seed}'),None])
    h=st.zeros(len(a))
    out=[]
    for u,v in zip(a.T,b.T):
        fields=torch.stack((u,v),1)
        h,y=st.step(h,torch.stack((fields,torch.zeros_like(fields)),2))
        out.append(y[:,1,0])
    return torch.stack(out,1)

@torch.no_grad()
def replay(n,relay,seed):
    t=torch.arange(192)
    base=torch.cos(t*torch.pi/4)
    gap=base.clone()
    gap[96]=0
    pulse=torch.zeros_like(base)
    pulse[2]=1
    noise=torch.tensor(np.random.default_rng(seed+80).choice([-1.,1.],len(t))).float()
    cases=dict(blank=0*base,pulse=pulse,negative=-pulse,constant=base**0,
               wave=base,gap=gap,half=torch.cos(t*torch.pi/8),noise=noise,
               switch=torch.where(t<96,base,torch.cos(t*torch.pi/8)))
    names=[f'{k}{amp}' for amp in (.15,.3) for k in cases]
    a=torch.stack([x*amp for amp in (.15,.3) for x in cases.values()])
    ring=Ring(lib.load(relay),n,B=len(a))
    b=torch.stack([ring.step(u)[:,-1] for u in a.T],1)
    reverse=PT.turn(b,'half')
    modes=dict(straight=(a,0*b),plain=(a,b),one=(a,reverse),
               two=(a,PT.turn(reverse,'half')),swap=(reverse,a),flip=(b,-a),
               ideal_return=(a,-torch.nn.functional.pad(a[:,:-n],(n,0))))
    y=add(*(torch.cat(z) for z in zip(*modes.values())),seed)
    data=dict(zip(modes,y.chunk(len(modes))))
    assert torch.equal(data['plain'],data['two'])
    # Send the actual signed residual through a second volume with a 16 tick return.
    if n==8:
        r=Ring(lib.load(relay),16,B=len(a))
        c=data['one']*.5
        data['cascade']=add(c,-torch.stack([r.step(u)[:,-1] for u in c.T],1),seed)
    return {k:{label:row.tolist() for label,row in zip(names,x)}
            for k,x in dict(input=a,delay=b,**data).items()}

if __name__=='__main__':
    for relay,seed in [('relay_avg_s3',1),('relay_dens_norm_s2',2)]:
        for n in (8,9,16):
            d=replay(n,relay,seed)
            save(f'sieve_{seed}_{n}',d)
            for case in ('blank','pulse','wave','half','noise'):
                print(seed,n,case,*[round(np.mean(np.square(v[case+'0.3'][-64:]))**.5,4) for v in d.values()],flush=True)
