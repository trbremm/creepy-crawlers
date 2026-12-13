"""Frozen interventions in hidden state space. Write raw grid and summary."""
import json
import torch

from .assay import EVEN, records
from .school import HERE, N, words, target


@torch.no_grad()
def explore(seed,net):
    gen = torch.Generator().manual_seed(seed+80000)
    suffix = torch.randint(2,(256,29),generator=gen).float()*2-1
    h = net(words(3))
    rows = {}
    for group,indices,sign in [("even",EVEN,1),("odd",[1,2,4,7],-1)]:
        corners = h[indices]
        delta = corners.mean(0)-corners
        random = torch.randn(4,256,N,generator=gen)
        random *= delta.norm(dim=1)[:,None,None]/random.norm(dim=2,keepdim=True)

        def probe(points):
            b,n,_ = points.shape
            final = net(suffix[:n].repeat(b,1),points.reshape(-1,N))
            return (net.output(final).view(b,n)*target(suffix[:n])*sign>0).float().mean(1)

        line = []
        for alpha in (0.,.25,.5,.75,1.):
            a = probe((corners+alpha*delta)[:,None].expand(-1,256,-1))
            b = probe(corners[:,None]+alpha*random)
            line.append([alpha,a.mean().item(),b.mean().item()])
        u,v = torch.meshgrid(torch.linspace(0,1,25),torch.linspace(0,1,25),indexing="xy")
        weights = torch.stack([(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],-1)
        states = weights.reshape(-1,4)@corners
        grid = torch.cat([probe(p[:,None].expand(-1,128,-1)) for p in states.split(64)]).view(25,25)
        rows[group] = dict(line=line,grid=grid.tolist(),min=grid.min().item(),
                           centre=grid[12,12].item(),indices=indices)
    return rows


if __name__=="__main__":
    torch.set_num_threads(1)
    results = {s:explore(s,net) for s,a,net in records() if a=="staged"}
    (HERE/"sheets.json").write_text(json.dumps(results)+"\n",encoding="utf-8")
    for s,row in results.items():
        print(s,[(k,v["min"],v["centre"],v["line"][-1]) for k,v in row.items()])
