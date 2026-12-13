"""Distinguish a parity-preserving time step from a continuous state path."""
import json
import torch

from .assay import records
from .paths import HERE, SEEDS, words, scan


def zero(net,h,n=1):
    return net(-torch.ones(len(h),n,dtype=h.dtype),h)


def phase(net,seed):
    a,b = net(words(3)[[1,2]])
    a1,b1 = zero(net,torch.stack([a,b]))
    a2,b2 = zero(net,torch.stack([a1,b1]))
    pairs = dict(original=(a,b),advance_A=(a1,b),advance_B=(a,b1),
                 both=(a1,b1),two_A=(a,a2),two_B=(b,b2))
    chords = {k:scan(net,torch.stack(v)) for k,v in pairs.items()}
    # A single positive pulse in each of twelve positions. Track without reinitializing.
    x = torch.eye(12)*2-1
    w = net.weights()
    h = torch.zeros(12,24)
    floor = torch.full((12,),float("inf"))
    for j in range(12):
        h = net.tick(h,x[:,j],w)
        floor = torch.minimum(floor,net.output(h)*torch.where(torch.arange(12)<=j,1,-1))
    v = -torch.ones(12)
    for _ in range(128):
        h = net.tick(h,v,w)
        floor = torch.minimum(floor,net.output(h))
    h1 = net.tick(h,v,w)
    h2 = net.tick(h1,v,w)
    late = zero(net,torch.stack([a,b]),128)
    nxt = zero(net,late)
    def distance(u,v):
        return (u-v).norm().item()
    return dict(chords=chords,pulse_floor=floor.tolist(),pulse_to_first=(h-h[0]).norm(dim=1).tolist(),
                pulse_two_error=(h2-h).norm(dim=1).tolist(),pulse_one_distance=(h1-h).norm(dim=1).tolist(),
                distance=distance(*late),swapped=distance(nxt[0],late[1]),
                two_step=(zero(net,nxt)-late).norm(dim=1).tolist(),logits=net.output(late).tolist())


if __name__=="__main__":
    torch.set_num_threads(1)
    data = {}
    for seed,tag,net in records():
        if tag!="staged":
            continue
        r = data[seed] = phase(net.requires_grad_(False),seed)
        print(seed,"bad",[v["bad"] for v in r["chords"].values()],
              "limits",round(r["distance"],4),round(r["swapped"],4),r["two_step"],
              "pulse",[round(v,1) for v in r["pulse_to_first"]],min(r["pulse_floor"]))
    (HERE/"phase.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
