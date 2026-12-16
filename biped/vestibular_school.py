"""Pilot a point-cloud temporal gyro/validity cell on synthetic sensor replays."""
import json, sys
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'library'))
import fieldpart as FP

torch.set_num_threads(1)
T, DT, STEPS = 30, .1, 200
DENSITIES = (.5,1.,2.,3.)
SEEDS = (11,29,47)


def batch(rng, n, missing=True):
    rate=np.zeros((n,T),np.float32); present=np.ones((n,T),np.float32)
    for i in range(n):
        start=int(rng.integers(3,10)); duration=int(rng.integers(4,10))
        rate[i,start:start+duration]=rng.uniform(-.45,.45)
        if missing and rng.random()<.5:
            gap=int(rng.integers(5,20)); present[i,gap:min(T,gap+int(rng.integers(1,5)))]=0
    theta=np.cumsum(rate*DT,axis=1)
    known=np.cumprod(present,axis=1)
    inputs=np.stack([rate*present/4, present-.5],axis=-1)
    return torch.tensor(inputs), torch.tensor(theta/.8), torch.tensor(known)


class Model(torch.nn.Module):
    def __init__(self,seed):
        super().__init__(); self.angle=FP.FieldPart(seed); self.valid=FP.FieldPart(seed+100)
    def forward(self,x,density,placement,history=True):
        strip=FP.CloudStrip([None,None,self.angle,self.valid],density,np.random.default_rng(placement))
        h=strip.zeros(x.shape[0]); out=[]
        for t in range(x.shape[1]):
            fields=torch.zeros(x.shape[0],2,2); fields[:,:,0]=x[:,t]
            if not history:
                h=strip.zeros(x.shape[0])
                h,_=strip.step(h,fields)  # let the present record cross the port
            h,a=strip.step(h,fields); out.append(a[:,2:4,0])
        return torch.stack(out,dim=1)


def train(seed,history):
    torch.manual_seed(seed); rng=np.random.default_rng(seed); model=Model(seed)
    opt=torch.optim.Adam(model.parameters(),lr=.01)
    for step in range(STEPS):
        x,y,k=batch(rng,16); m=1. if step<50 else float(rng.choice(DENSITIES))
        pred=model(x,m,int(rng.integers(2**30)),history)
        loss=(((pred[:,:,0]-y)**2)*k).sum()/k.sum() + ((pred[:,:,1]-(k-.5))**2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.); opt.step()
        if step in (0,99,199): print('seed',seed,'history',history,'step',step+1,'loss',round(float(loss),4),flush=True)
    return model.eval()


@torch.no_grad()
def assess(model, history, m, seed):
    x,y,k=batch(np.random.default_rng(9000+seed),128)
    p=model(x,m,70000+seed,history).numpy(); y=y.numpy(); k=k.numpy()
    known=k.astype(bool); unknown=~known
    rmse=float(np.sqrt(np.mean(((p[:,:,0]-y)*.8)[known]**2)))
    validity=float(np.mean((p[:,:,1][unknown]<0))) if unknown.any() else None
    # Same observed history, different truth: only one can be correct.
    attack=np.zeros((2,T,2),np.float32); attack[:,:,1]=.5; attack[:,5:13,0]=.4/4
    a=model(torch.tensor(attack),m,70000+seed,history).numpy()
    assert np.array_equal(a[0],a[1])
    confident=bool(a[0,-1,1]>=0)
    predicted=float(a[0,-1,0]*.8)
    return dict(density=m,rmse_rad=rmse,missing_unknown_fraction=validity,
                identical_pair_prediction_rad=predicted,identical_pair_confident=confident,
                identical_pair_truth_rad=[.32,0.])


def main():
    results=[]
    for history in (True,False):
        for seed in SEEDS:
            model=train(seed,history)
            scores=[assess(model,history,m,seed) for m in DENSITIES]
            results.append(dict(seed=seed,history=history,scores=scores,
                                weights={k:v.detach().numpy().tolist() for k,v in model.state_dict().items()}))
            print('scores',seed,history,[(x['density'],round(x['rmse_rad'],3),round(x['missing_unknown_fraction'],3)) for x in scores],flush=True)
    path=Path(__file__).parent/'results/vestibular_school_20261211_corrected.json'
    with path.open('x',encoding='utf-8') as f: json.dump(dict(steps=STEPS,dt=DT,results=results),f,indent=2)

if __name__=='__main__': main()
