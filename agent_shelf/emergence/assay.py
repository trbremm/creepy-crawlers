"""Measure frozen states. No probe trains a new readout."""
from itertools import combinations
import json
from statistics import mean

import torch

from .school import Cloud, HERE, N, load, target, words

EVEN = [0,3,5,6]
PARTITIONS = [[0,*c] for c in combinations(range(1,8),3)]


def tetra(points):
    # 6 sqrt(2) times Euclidean volume at unit RMS edge length.
    p = points.double()
    dist = torch.pdist(p)
    d = p[1:]-p[0]
    scale = dist.square().mean().sqrt().clamp_min(1e-12)
    quality = (2*torch.linalg.det(d@d.T)).clamp_min(0).sqrt()/scale**3
    cv = dist.std(unbiased=False)/scale
    return float(quality),float(cv)


def halves(x,ids):
    return x[ids],x[[j for j in range(8) if j not in ids]]


def shape(x):
    a,b = halves(x,EVEN)
    group = torch.stack([x[[0,6]].mean(0),x[[1,7]].mean(0),
                         x[[2,4]].mean(0),x[[3,5]].mean(0)])
    q,cv = tetra(group)
    values = [tetra(p) for p in (a,b)]
    floor = min(v[0] for v in values)
    worst = max(v[1] for v in values)
    rank = 1+sum(min(tetra(p)[0] for p in halves(x,ids))>floor+1e-8 for ids in PARTITIONS)
    sep = (a.mean(0)-b.mean(0)).norm().item()
    radius = mean((p-p.mean(0)).norm(dim=1).square().mean().sqrt().item() for p in (a,b))
    return dict(history_q=floor,history_cv=worst,history_rank=rank,
                regular_history=int(floor>=.8 and worst<=.2),
                transition_q=q,transition_cv=cv,regular_transition=int(q>=.8 and cv<=.2),
                radius_ratio=radius/max(sep,1e-10))


def physical(net,h,gen):
    xyz = net.positions()
    # Centre of positive excess above each unit's own eight-history mean.
    mass = (h-h.mean(0)).clamp_min(0)
    mass = mass/mass.sum(1,keepdim=True).clamp_min(1e-10)
    actual = shape(mass@xyz)
    def quality(p):
        a,b = halves(p,EVEN)
        tr = torch.stack([p[[0,6]].mean(0),p[[1,7]].mean(0),
                          p[[2,4]].mean(0),p[[3,5]].mean(0)])
        return min(tetra(a)[0],tetra(b)[0]),tetra(tr)[0]
    null = [quality(mass@xyz[torch.randperm(N,generator=gen)]) for _ in range(99)]
    for j,k in enumerate(("history","transition")):
        actual[k+"_tail"] = (1+sum(pair[j]>=actual[k+"_q"] for pair in null))/100
    return actual


def intervention(net,h):
    # Select opposite populations on length four. Intervene at length three.
    x = words(4)
    states = net(x)
    contrast = states[target(x)>0].mean(0)-states[target(x)<0].mean(0)
    order = contrast.argsort()
    chosen = torch.cat((order[:3],order[-3:]))
    # Randomly permute within adjacent groups of four units by RMS activity.
    bins = states.square().mean(0).argsort().reshape(6,4)
    gen = torch.Generator().manual_seed(941)
    masks = [chosen]
    for _ in range(64):
        perm = torch.arange(N)
        for group in bins:
            perm[group] = group[torch.randperm(4,generator=gen)]
        masks.append(perm[chosen])
    swap = torch.zeros(len(masks),N,dtype=torch.bool)
    swap.scatter_(1,torch.stack(masks),True)
    idx = torch.arange(8)
    donor = h[idx^4]
    mix = torch.where(swap[:,None,:],donor,h)
    suffix = words(2).repeat(8,1)
    def finish(state):
        return net.output(net(suffix.repeat(len(state),1),
                              state.repeat_interleave(4,dim=1).reshape(-1,N))).reshape(len(state),32)>0
    base = finish(h[None])
    opp = finish(donor[None])
    equal = finish(h[idx^6][None])
    moved = (finish(mix)!=base).float().mean(1)
    # Opposite groups should exchange their differential response under a flip.
    before = h[:,order[-3:]].mean(1)-h[:,order[:3]].mean(1)
    after = torch.stack([net(torch.full((8,1),v),h) for v in (-1.,1.)])
    post = after[:,:,order[-3:]].mean(2)-after[:,:,order[:3]].mean(2)
    return dict(same_change=(equal!=base).float().mean().item(),
                opposite_change=(opp!=base).float().mean().item(),
                selective=moved[0].item(),matched=moved[1:].mean().item(),
                complementary=int(contrast[order[2]]<0<contrast[order[-3]]),
                balance=((before.sign()[None,:]*post.sign())==torch.tensor([[1],[-1]])).float().mean().item())


def correct(net,x):
    return (net.output(net(x))*target(x)>0).float().mean().item()


@torch.no_grad()
def assay(net,seed):
    gen = torch.Generator().manual_seed(seed+100000)
    def noisy(x,lo,hi):
        return x*(lo+(hi-lo)*torch.rand(x.shape,generator=gen))
    x = words(3)
    h = net(x)
    result = dict(activity=shape(h),physical=physical(net,h,gen),swap=intervention(net,h))
    unit = {str(n):correct(net,words(n)) for n in range(2,11)}
    a = words(10)
    time = dict(unit=unit,jitter10=correct(net,noisy(a,.75,1.25)),
                weak10=correct(net,noisy(a,.35,.65)),unit14=correct(net,words(14)))
    long = (2*torch.randint(2,(4096,32),generator=gen)-1).float()
    time["unit32"] = correct(net,long)
    time["jitter32"] = correct(net,noisy(long,.75,1.25))
    time["hold6"] = correct(net,torch.cat([x.repeat_interleave(4,0),-torch.ones(32,6),words(2).repeat(8,1)],1))
    time["flip6"] = correct(net,torch.cat([x.repeat_interleave(4,0),torch.ones(32,6),words(2).repeat(8,1)],1))
    # Check every directed branch of the binary history tree at prefix length 9.
    parent = net(words(9))
    branches = [net(torch.full((len(parent),1),v),parent) for v in (-1.,1.)]
    for key,p,sign in zip(("preserve","reverse"),branches,(1,-1)):
        time[key] = (net.output(parent)*net.output(p)*sign>0).float().mean().item()
    time["motion"] = torch.stack([(p-parent).abs().mean() for p in branches]).mean().item()
    result["time"] = time
    baseline = Cloud(seed,net.arm)
    result["initial"] = shape(baseline(x))
    result["xyz_initial"] = physical(baseline,baseline(x),gen)
    return result


def records():
    for name in ("scout","replication","long"):
        for data in json.loads((HERE/(name+".json")).read_text()):
            seed,arm = data["seed"],data["arm"]
            yield seed,data.get("tag",arm),load(seed,arm,data["state"])


if __name__=="__main__":
    torch.set_num_threads(1)
    rows = [dict(seed=s,arm=a,**assay(net,s)) for s,a,net in records()]
    (HERE/"measurements.json").write_text(json.dumps(rows,allow_nan=False)+"\n",encoding="utf-8")
