"""Counterfactual state replacements in frozen networks."""
import json
from itertools import combinations
from statistics import mean

import torch

from .assay import records, shape
from .school import HERE, N, words, target


@torch.no_grad()
def probe(net,seed):
    gen = torch.Generator().manual_seed(seed+70000)
    prefix = words(3)
    h = net(prefix)
    y = target(prefix)
    means = torch.stack([h[y==label].mean(0) for label in y])
    suffix = torch.randint(2,(512,29),generator=gen).float()*2-1
    truth = -y[:,None]*target(suffix)[None,:]
    noise = torch.randn(512,N,generator=gen)
    def score(states,sigma=0.):
        start = states[:,None,:]+noise[None]*sigma
        final = net(suffix.repeat(8,1),start.reshape(-1,N))
        z = net.output(final).reshape(8,-1).sign()
        stats = {True:[],False:[]}
        for a,b in combinations(range(8),2):
            equal = bool(y[a]==y[b])
            stats[equal].append(((z[a]==z[b])==equal).float().mean().item())
        return dict(accuracy=(z==truth).float().mean().item(),
                    by_history=(z==truth).float().mean(1).tolist(),
                    same=mean(stats[True]),opposite=mean(stats[False]))
    rows = dict(intact=score(h),pair=score(means),shared=score(h.mean(0).expand_as(h)),
                small=score(h,.1),large=score(h,.3))
    # Interpret the first sign as the initial side and the rest as seam crossings.
    side = torch.tensor([[-1.],[1.]]).repeat_interleave(len(suffix),0)
    events = suffix.repeat(2,1)
    expected = side[:,0]
    for v in events.T:
        expected = torch.where(v>0,-expected,expected)
    rows["side"] = (net.output(net(torch.cat([side,events],1))).sign()==expected).float().mean().item()
    perturbed = prefix.repeat_interleave(64,0)*(.75+.5*torch.rand(512,3,generator=gen))
    responses = net(perturbed).view(8,64,N)
    rows["jitter"] = shape(responses.mean(1))
    rows["variation"] = (responses-responses.mean(1,keepdim=True)).norm(dim=2).mean().item()
    rows["within_edge"] = torch.pdist(responses.mean(1)[y>0]).mean().item()
    rows["shift"] = (net.positions()-net.anchor).norm(dim=1).mean().item()
    old = net.move.clone()
    net.move.zero_()
    rows["anchor"] = score(net(prefix))
    net.move.copy_(old)
    return rows


if __name__=="__main__":
    torch.set_num_threads(1)
    runs = [dict(seed=s,arm=a,**probe(net,s)) for s,a,net in records()
            if s>=442 and a in ("local10","mixed","staged")]
    (HERE/"transfer.json").write_text(json.dumps(runs,allow_nan=False)+"\n",encoding="utf-8")
