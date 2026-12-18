"""Run python -B -m pandora.voronoi_growth. Offline isolated Growing tissue."""
import json
import argparse
import numpy as np
import torch
from .surfaces import anatomy
from mendel.unary import Unary
from volumes.somatic_buds import Growing


def trial(seed,mode):
    K,F,_,_=anatomy()
    c=Unary(F)
    n=len(K)
    valid=F.sum(0)==0

    def grow(modes):
        return Growing(c,K,F,seed,[c.read("|") for _ in modes],
                       np.zeros((len(modes),n)),modes)

    # Independent single pulses on virgin tissue. No developmental writes.
    probe=grow(["fixed"]*2)
    frames=[]
    for t in range(48):
        probe.wave(torch.eye(2)*float(t==0))
        frames.append(probe.x[:,:n].abs().numpy().copy())
    seen=np.stack(frames)>=.01
    assert seen.any(0)[:,valid].all()
    gap=seen.argmax(0)[0]-seen.argmax(0)[1]
    lags=[0,-2,2]
    h=grow(["tissue","fixed"]*3)
    local=np.zeros((3,n),bool)
    for t in range(24 if mode else 24*48):
        u=t%48
        drive=torch.tensor([[u==max(d,0),u==max(-d,0)] for d in lags],
                           dtype=torch.float32).repeat_interleave(2,dim=0)
        h.wave(drive)
        h.learn(torch.ones(6)*(.1 if mode=='weak' else 1))
        local |= h.accum[1::2,:n].numpy()>=1
    out=[]
    for i,d in enumerate(lags):
        row=2*i
        ids=h.parents[row,:h.count[row]].tolist()
        # Assign descendants to the original spring for comparable addresses.
        roots=[]
        for j in ids:
            roots.append(j if j<n else roots[(j-n)//2])
        births=np.bincount(roots,minlength=n)
        if i==0:
            sync=births.copy()
        assert not births[~valid].any()
        band=abs(gap+d)<=1
        old=abs(gap)<=1
        def count(mask):
            m=valid & mask
            return [int(m.sum()),int(births[m].sum()),int(local[i,m].sum()),int(sync[m].sum())]
        out.append(dict(delay_left=d,band=count(band),outside=count(~band),
                        new_only=count(band & ~old),old_only=count(old & ~band),
                        first=roots[:5],denied=int(h.denied[row])))
    return dict(seed=seed,eligible=int(valid.sum()),trials=out)


if __name__=="__main__":
    torch.set_num_threads(1)
    parser=argparse.ArgumentParser()
    parser.add_argument('--short',choices=['weak','full'])
    args=parser.parse_args()
    print(json.dumps([trial(s,args.short) for s in (543,544,545)],indent=2))
