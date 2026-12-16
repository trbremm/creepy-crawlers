"""Search paths through the hidden state cube of the frozen parity clouds."""
import json
import torch

from .assay import records
from .school import HERE, words

DEPTH = 8
SEEDS = (442,446)


def models():
    torch.set_num_threads(1)
    for seed,tag,net in records():
        if tag=="staged" and seed in SEEDS:
            yield seed,net.requires_grad_(False)


def margins(net,h,depth=DEPTH):
    """Row i gives every signed answer from start i, including time zero."""
    w = net.weights()
    signs = h.new_ones(1)
    states = h[:,None,:]
    rows = []
    for t in range(depth+1):
        rows.append(net.output(states)*signs)
        if t<depth:
            drive = states@w.T+net.bias
            states = torch.cat(((drive-net.drive).tanh(),(drive+net.drive).tanh()),dim=1)
            signs = torch.cat((signs,-signs))
    return torch.cat(rows,dim=1)


def polygon(nodes,n):
    t = torch.linspace(0,1,n+1)[:-1,None]
    return torch.cat([torch.lerp(a,b,t) for a,b in zip(nodes,nodes[1:])]+[nodes[-1:]])


def trials(net):
    h = net(words(3))
    a,b = h[1],h[2]
    yield "line",torch.stack([a,b])
    for i in (4,7):
        yield format(i,"03b"),torch.stack([a,h[i],b])
    pre = net(words(3)[[1,2],:2])@net.weights().T+net.bias+words(3)[[1,2],2:]*net.drive
    yield "preactivation",torch.tanh(polygon(pre,256))


def scan(net,nodes):
    pts = polygon(nodes,max(1,256//(len(nodes)-1)))
    row = margins(net,pts).amin(1)
    return dict(minimum=row.min().item(),bad=int((row<=0).sum()),points=len(pts))


def fit(net,seed,attempt):
    h = net(words(3))
    a,b = h[1],h[2]
    gen = torch.Generator().manual_seed(seed+attempt*100)
    bends = (1,1,1,3,7,7,7,7)[attempt]
    init = polygon(torch.stack([a,b]),bends+1)[1:-1]
    if attempt in (1,3,4):
        init = polygon(torch.stack([a,h[7],b]),(bends+1)//2)[1:-1]
    if attempt in (2,5,6,7):
        init = (init+.5*torch.randn(init.shape,generator=gen)).clamp(-1,1)
    v = torch.nn.Parameter(init)
    opt = torch.optim.Adam([v],lr=.045)
    best = -float("inf")
    for t in range(300):
        nodes = torch.cat((a[None],v,b[None]))
        if t%25==0:
            with torch.no_grad():
                minimum = scan(net,nodes)["minimum"]
                if minimum>best:
                    best,chosen = minimum,nodes.detach().clone()
                if best>1.5:
                    break
        m = margins(net,polygon(nodes,48//(bends+1)),3 if t<65 else 5 if t<155 else 7)
        loss = (2.5-m).relu().square().mean()+.001*nodes.diff(dim=0).square().sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
        with torch.no_grad():
            v.clamp_(-1.,1.)
    return chosen,best,t


def search(seed,net):
    controls = {label:scan(net,v) for label,v in trials(net)}
    attempts = []
    best = -float("inf")
    for attempt in range(8):
        nodes,score,t = fit(net,seed,attempt)
        attempts.append([attempt,t,score])
        print(seed,attempt,t,score,flush=True)
        if score>best:
            chosen,best = nodes,score
        if best>1.:
            break
    return dict(controls=controls,attempts=attempts,nodes=chosen.tolist(),
                length=chosen.diff(dim=0).norm(dim=1).sum().item(),
                chord=(chosen[0]-chosen[-1]).norm().item())


if __name__=="__main__":
    data = {s:search(s,net) for s,net in models()}
    (HERE/"paths.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
