"""Run from this directory. Export final weights directly into the port."""
import json
from pathlib import Path
import torch
from torch import nn

torch.set_num_threads(1)

def samples(n):
    # Independent gaps. Include blanks and silence crossing a restart.
    codes = torch.randint(2, (n, 2))
    gaps = torch.where(codes.bool(), 110 + 51*torch.rand(n,2), 45 + 41*torch.rand(n,2))
    missing = torch.rand(n,2) < .09
    gaps = torch.where(missing, 0., gaps)
    stale = torch.rand(n,2) < .09
    gaps = torch.where(stale, 260 + 740*torch.rand(n,2), gaps)
    late = torch.rand(n,1) < .22
    age = torch.where(late, 260 + 740*torch.rand(n,1), 165*torch.rand(n,1))
    y = (codes[:,0] != codes[:,1]) & ~(missing | stale).any(1) & ~late[:,0]
    return torch.cat([gaps,age],1)/100, y.float()

for seed in (1,2,3):
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(3,24), nn.Tanh(), nn.Linear(24,16), nn.Tanh(), nn.Linear(16,1))
    opt = torch.optim.Adam(net.parameters(), lr=.015)
    for step in range(2400):
        x,y = samples(512)
        loss = nn.functional.binary_cross_entropy_with_logits(net(x).flatten(),y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    g = torch.tensor([0,47,65,84,112,135,159,300,1000])
    x = torch.cartesian_prod(g,g,g,torch.tensor([0,160,320]))
    a,b,c,t = x.T
    valid = (a*b*c>0) & (x.max(1).values<=160)
    y = valid & ((a<98) != (b<98)) & ((b<98) != (c<98))
    z = torch.stack([net(x[:,idx]/100).flatten() for idx in ([0,1,3],[1,2,3])]).amin(0).sigmoid()
    print(seed, 'screen errors', int(torch.where(y,z<.8,z>.2).sum()), 'of', len(y), flush=True)
    params = json.dumps([p.detach().tolist() for p in net.parameters()])
    Path(f's{seed}.cjs').write_text(Path('reader.template').read_text().replace('PARAMETERS',params))
