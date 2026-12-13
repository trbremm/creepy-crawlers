"""Check an edge picked on the grid with fresh continuations."""
import json
import torch

from .assay import records
from .school import HERE, words, target


@torch.no_grad()
def check(seed,net):
    gen = torch.Generator().manual_seed(seed+90000)
    suffix = torch.randint(2,(4096,29),generator=gen).float()*2-1
    a,b = net(words(3)[[1,2]])
    result = []
    for t in (0.,.5,1.):
        h = (a*(1-t)+b*t).expand(len(suffix),-1)
        initial = net.output(h[:1]).item()
        first = net(suffix[:,:1],h)
        z = net.output(net(suffix,h))
        result.append(dict(fraction=t,initial=initial,
                           after_one=(net.output(first)*target(suffix[:,:1])<0).float().mean().item(),
                           correct=int((z*target(suffix)<0).sum())))
    return result


if __name__=="__main__":
    torch.set_num_threads(1)
    runs = {s:check(s,net) for s,a,net in records() if a=="staged"}
    for seed,rows in runs.items():
        print(seed,[(round(r["initial"],3),r["after_one"],r["correct"]) for r in rows])
    (HERE/"edge.json").write_text(json.dumps(runs,indent=2)+"\n",encoding="utf-8")
