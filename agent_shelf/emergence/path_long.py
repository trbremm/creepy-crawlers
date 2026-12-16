"""Long fresh probes. A trial fails once any prefix is wrong."""
import json
import torch

from .assay import records
from .bridges import endpoints
from .paths import HERE, polygon


@torch.no_grad()
def probe(net,nodes,suffix):
    points = polygon(nodes,64)
    w = net.weights()
    full,terminal = [],[]
    first = torch.zeros(suffix.shape[1]+1,dtype=torch.long)
    for p in points.split(8):
        h = p[:,None,:].expand(-1,len(suffix),-1)
        alive = net.output(h)>0
        first[0] += (~alive).sum()
        sign = torch.ones(len(suffix))
        for t,x in enumerate(suffix.T):
            sign *= -x
            h = torch.tanh(h@w.T + x[:,None]*net.drive+net.bias)
            ok = net.output(h)*sign>0
            first[t+1] += (alive & ~ok).sum()
            alive &= ok
        full.extend(alive.sum(1).tolist())
        terminal.extend(ok.sum(1).tolist())
    assert sum(full)+int(first.sum())==len(points)*len(suffix)
    return dict(all_steps=full,final=terminal,first_error=first.tolist())


if __name__=="__main__":
    torch.set_num_threads(3)
    results = {}
    for seed,tag,net in records():
        if tag!="staged":
            continue
        row = results[seed] = {}
        gen = torch.Generator().manual_seed(seed+212000)
        suffix = 2*torch.randint(2,(4096,29),generator=gen).float()-1
        for key,nodes in endpoints(net.requires_grad_(False)).items():
            record = row[key] = probe(net,nodes,suffix)
            print(seed,key,min(record["all_steps"]),min(record["final"]),flush=True)
    (HERE/"path_long.json").write_text(json.dumps(results)+"\n",encoding="utf-8")
