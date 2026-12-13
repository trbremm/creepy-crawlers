"""Whole-segment interval checks for the real-valued frozen recurrence."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import json
import numpy as np
import torch

from .assay import records
from .paths import HERE, DEPTH, scan, words
from .phase import zero

PAIRS = ((0,0),(1,0),(0,1),(1,1),(2,1),(1,2))
PAD = 1.e-8


def endpoints(net):
    pair = net(words(3)[[1,2]])
    sets = [pair,zero(net,pair),zero(net,pair,2)]
    return {f"{i}{j}":torch.stack([sets[i][0],sets[j][1]]) for i,j in PAIRS}


def tanh_approx(x):
    # Bound elementary-function error without depending on libm tanh.
    # On |u| <= 1/4 truncate sinh after u^9 and cosh after u^8.
    assert np.abs(x).max()<=16
    u = x/64
    z = u*u
    sh = u*(1+z*(1/6+z*(1/120+z*(1/5040+z/362880))))
    ch = 1+z*(1/2+z*(1/24+z*(1/720+z/40320)))
    t = sh/ch
    for _ in range(6):
        t = 2*t/(1+t*t)
    return t


def enclose(net,nodes,left,right,depth):
    # Track boxes separately per suffix and segment. The input bit is exact.
    w,drive,bias,read,offset = [p.double().numpy() for p in
                                (net.weights().T,net.drive,net.bias,net.read,net.offset)]
    assert max(np.abs(p).max() for p in (w,drive,bias,read,offset))<16
    a,b = nodes.double().numpy()
    c = a+((left+right)*.5)[:,None]*(b-a)
    r = ((right-left)*.5)[:,None]*abs(b-a)+1e-12
    size = len(c)
    signs = np.ones(1)
    lower = np.full(size,np.inf)
    for k in range(depth+1):
        m = ((c@read+offset).reshape(-1,size)*signs[:,None] -
             (r@abs(read)).reshape(-1,size)-PAD)
        lower = np.minimum(lower,m.min(0))
        if k==depth:
            break
        z = c@w+bias
        radius = r@abs(w)+1e-10
        hi = tanh_approx(np.concatenate([z+radius-drive,z+radius+drive]))
        lo = tanh_approx(np.concatenate([z-radius-drive,z-radius+drive]))
        c,r = (hi+lo)/2,(hi-lo)/2+PAD
        signs = np.concatenate((signs,-signs))
    return lower


def cover(net,nodes,depth=DEPTH):
    pending = np.array([0.])
    span = 1.
    certified = 0
    worst = float("inf")
    while len(pending):
        lower = np.concatenate([enclose(net,nodes,p,p+span,depth)
                                for p in np.array_split(pending,(len(pending)+31)//32)])
        ok = lower>0
        if ok.any():
            worst = min(worst,float(lower[ok].min()))
            certified += int(ok.sum())
        pending = pending[~ok]
        if certified+len(pending)*2>4096:
            break
        if len(pending):
            span /= 2
            pending = np.concatenate([pending,pending+span])
    return dict(pieces=certified,unresolved=len(pending),width=span,
                floor=worst if certified else None)


if __name__=="__main__":
    torch.set_num_threads(1)
    data = {}
    for seed,tag,net in records():
        if tag!="staged":
            continue
        row = data[seed] = {}
        for key,nodes in endpoints(net.requires_grad_(False)).items():
            result = row[key] = scan(net,nodes)
            if result["bad"]==0:
                result.update(cover(net,nodes))
            print(seed,key,result,flush=True)
    (HERE/"bridges.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
