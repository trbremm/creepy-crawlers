"""Supervised contact orientation school. Only training histories enter this process."""
import json
from pathlib import Path
import numpy as np
import torch
from volumes.receiver import Receiver
from .receiver_cases import recipe, develop


def train(model, data, seed, fixed=False, settings=None):
    torch.manual_seed(seed)
    trace,_ = model.bend(data["shape"],data["probe"],**(settings or {}))
    x = torch.from_numpy(trace)*1000
    y = torch.from_numpy(data["target"])
    w,b = torch.from_numpy(model.W),torch.from_numpy(model.base)
    g = torch.randn(16,3,dtype=torch.float64,requires_grad=not fixed)
    h = torch.zeros(16,dtype=torch.float64,requires_grad=True)
    offset = torch.zeros((),dtype=torch.float64,requires_grad=True)
    opt = torch.optim.Adam([g,h,offset],lr=.06)
    for it in range(600):
        opt.zero_grad()
        state = torch.zeros_like(x[0,:,:,0])
        for u in x:
            signal = (u*g).sum(-1)+state@w.T+b
            state = state+model.alpha*(torch.tanh(signal)-state)
        pred = state@h+offset
        loss = torch.nn.functional.softplus(-y*pred).mean()+.0001*(h*h).mean()
        loss.backward()
        opt.step()
    cp = dict(receptors=(1000*g.detach()).tolist(),head=h.detach().tolist(),bias=offset.item())
    logits = model.read(trace,cp)[0]
    with torch.no_grad():
        state = torch.zeros_like(x[0,:,:,0])
        for u in x:
            state = state+model.alpha*(torch.tanh((u*g).sum(-1)+state@w.T+b)-state)
        np.testing.assert_allclose(logits,(state@h+offset).numpy(),atol=1e-10)
    return cp


def school(cases,folder):
    torch.set_num_threads(1)
    folder.mkdir(parents=True,exist_ok=False)
    for seed in range(1,4):
        dna = recipe(seed)
        _,board = develop(dna)
        model = Receiver(board,dna)
        data = np.load(cases/f"train-{seed}.npz")
        x = data["single"]
        center = x.mean(0)
        z = x-center
        ridge = np.linalg.solve(z.T@z+1e-10*np.eye(16),z.T@data["target"])
        fixed = [train(model,data,seed+10*k,True) for k in range(3)]
        learned = train(model,data,seed)
        cp = dict(recipe=dna,fixed=fixed,learned=learned,
                  single=dict(center=center.tolist(),weights=ridge.tolist()))
        (folder/f"reader-{seed}.json").write_text(json.dumps(cp,allow_nan=False),encoding="utf8")
        print(seed,flush=True)


if __name__=="__main__":
    import sys
    school(*map(Path,sys.argv[1:]))
