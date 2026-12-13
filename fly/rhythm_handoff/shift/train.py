"""Two tied circular neural fields. Only next-frame reconstruction teaches motion."""
import json
from pathlib import Path
import torch as t

t.set_num_threads(1)
N=12
def sample(n,limit=.065):
    center=t.rand(n,1)*N
    speed=(2*t.rand(n,1)-1)*limit
    width=.5+.24*t.rand(n,1)
    strength=.24+.39*t.rand(n,1)
    other=t.rand(n,1)*N
    clutter=(t.rand(n,1)<.45)*.55
    def spot(c,w):
        d=(t.arange(N)-c+6)%12-6
        return t.exp(-.5*(d/w)**2)
    def frame(i):
        return strength*spot(center+i*speed,width)+clutter*spot(other+i*speed,.55)
    return frame(-1),frame(0),frame(1),speed

def patches(x):
    return t.stack([x.roll(1,1),x,x.roll(-1,1)],-1)
def slope(x):
    return (x.roll(1,1)-x.roll(-1,1))/2

def estimate(a,b,w,bias,g):
    # The same neuron sees the patch in either orientation, on both rings.
    def encode(x):
        p=patches(x)
        return t.tanh(t.stack([p,p.flip(2)])@w+bias)
    old,new=encode(a),encode(b)
    # Opposite oriented cross-ring products. Antisymmetric in space and time.
    correlation=old[0]*new[1]-old[1]*new[0]
    return (correlation@g).mean(1,keepdim=True)

if __name__=='__main__':
    for seed in range(1,4):
        t.manual_seed(seed)
        params=[t.nn.Parameter(x) for x in (t.randn(3,8)*2,t.randn(8)*.25,t.randn(8))]
        opt=t.optim.Adam(params,lr=.035)
        for i in range(1100):
            a,b,c,_=sample(96)
            pred=b+estimate(a,b,*params)*slope(b)
            loss=((pred-c)**2).mean()*10000
            opt.zero_grad()
            loss.backward()
            opt.step()
        with t.no_grad():
            t.manual_seed(735092)
            a,b,c,v=sample(4096)
            u=estimate(a,b,*params)
            ratio=float(((b+u*slope(b)-c)**2).sum()/((b-c)**2).sum())
            data=dict(seed=seed,ratio=ratio,sign=float((u*v>0).float().mean()),
                      sample=[(a[0]+.05).tolist(),(b[0]+.05).tolist(),u[0].item()])
            data.update({k:v.tolist() for k,v in zip(['w','bias','g'],params)})
            Path(f's{seed}.json').write_text(json.dumps(data,indent=2))
            print(seed,ratio,data['sign'],flush=True)
