"""Two depth-staged attempts with fixed endpoints."""
import json
import torch

from .paths import HERE, models, margins, polygon, words


def fit(net,seed,start):
    a,b,c = net(words(3)[[1,2,7]])
    init = torch.stack([a,b]) if start==0 else torch.stack([a,c,b])
    v = torch.nn.Parameter(polygon(init,16//(len(init)-1))[1:-1].clone())
    rows = []
    for depth in (1,2,4,8):
        opt = torch.optim.Adam([v],lr=.022)
        best = -float("inf")
        for t in range(250):
            nodes = torch.cat((a[None],v,b[None]))
            if t%10==0:
                with torch.no_grad():
                    z = margins(net,polygon(nodes,16),depth).min().item()
                    if z>best:
                        saved,best = nodes.detach().clone(),z
                    if best>=.9:
                        break
            m = margins(net,polygon(nodes,6),depth)
            gap = (1.3-m).relu()
            loss = gap.square().mean()+.02*gap.amax(1).mean()+.0005*nodes.diff(dim=0).square().sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            with torch.no_grad():
                v.clamp_(-1.,1.)
        print(seed,start,depth,best,flush=True)
        rows.append(dict(depth=depth,minimum=best,nodes=saved.tolist()))
        if best<=0:
            break
        with torch.no_grad():
            v.copy_(saved[1:-1])
    return rows


if __name__=="__main__":
    result = {s:[fit(net,s,i) for i in range(2)] for s,net in models()}
    (HERE/"stages.json").write_text(json.dumps(result)+"\n",encoding="utf-8")
