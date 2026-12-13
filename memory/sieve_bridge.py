"""Compare the same spatial tap with and without a second trip."""
import numpy as np
import torch
from sieve_volume import save, Ring, lib, add

def worlds(seed):
    r=np.random.default_rng([seed,39])
    x=r.integers(2,size=(64,160))*.3
    dry=x.copy()
    high=x.copy()
    dry[:,96:]=0
    high[:,96:]=.3
    pulse=np.zeros((2,160))
    pulse[1,2]=.3
    return np.vstack((r.integers(2,size=x.shape)*.3,x,dry,high,pulse))

@torch.no_grad()
def replay(relay,seed,x):
    ring=Ring(lib.load(relay),8,B=len(x)*3)
    a=x.repeat(3,1)
    g=torch.repeat_interleave(torch.tensor([0.,-.5,.5]),len(x))
    history=[]
    for u in a.T:
        # External linear feedback junction. One tick to write a return.
        history.append(ring.step(u+g*ring.last())[:,-1])
    b=torch.stack(history,1)
    out={}
    for s in (-1,1):
        for gain,r in zip((0,-.5,.5),b.chunk(3)):
            if gain*s<0:
                continue
            y=add(x,s*r,seed).numpy().reshape(3,258,-1)
            energy=np.mean(y[:,:256,128:]**2,axis=2).reshape(3,4,64)
            threshold=np.sort(energy[:,0].flatten())[1]
            hits=(energy<threshold).sum(axis=(0,2))
            print(seed,s,gain,round(float(threshold),5),hits,energy.mean(axis=(0,2)).round(4))
            out[f'{s}/{gain}']=dict(energy=energy.tolist(),threshold=float(threshold),
                                     hits=hits.tolist(),blank_pulse=y[0,-2:].tolist())
    return out

if __name__=='__main__':
    x=torch.tensor(np.vstack([worlds(i) for i in (143,271,509)]),dtype=torch.float32)
    save('sieve_bridge',[replay(relay,i,x) for i,relay in
         enumerate(('relay_avg_s3','relay_dens_norm_s2'),1)])
