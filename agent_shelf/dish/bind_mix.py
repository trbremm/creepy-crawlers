"""Matched exposure comparison. Reuse unchanged states and score both on fresh rows."""
import sys
import random
from pathlib import Path
import json
import torch
from torch.nn import functional as F
import bind as b
from bind_cache import table,collect


def render(y,a,fields,t,group):
    d = []
    for i in range(2):
        for j in range(2):
            u,v = a^i,fields[i]^j
            d.append(y[2*v+u if t else 2*u+v])
    r = table(d,a,fields,group,t)
    assert r["values"]==y
    return r


def run(cache,root):
    rows,h,m = torch.load(cache,map_location="cpu",weights_only=True)
    rng = random.Random(1072)
    ids = rng.sample(range(b.N),128)
    new = [render(rows[i]["values"],rng.randrange(2),rng.choice([(0,0),(1,1),(1,0)]),True,"train") for i in ids]
    seen = {tuple(sorted(r["values"])) for r in rows}
    for i in range(12):
        while True:
            y = rng.sample(range(1,10),4)
            if tuple(sorted(y)) not in seen:
                seen.add(tuple(sorted(y)))
                break
        for t in (False,True):
            for f in [(0,0),(0,1)]:
                group = ("need" if t else "action")+str(f[1])
                new.append(render(y,i%2,f,t,group))
    new,z,pad = collect(None,new)
    original_width = z.size(1)
    width = max(h.size(1),z.size(1))
    def align(x,mask):
        d = width-x.size(1)
        return b.features(F.pad(x,(0,0,d,0)),F.pad(mask,(d,0))),F.pad(mask,(d,0))
    x,mask = align(h[:b.N],m[:b.N])
    z,pad = align(z,pad)
    for row in new:
        row["addresses"] = [j+width-original_width for j in row["addresses"]]
    x[ids],mask[ids] = z[:128],pad[:128]
    y = torch.tensor([r["values"] for r in rows[:b.N]])
    root.mkdir()
    judge = b.needs.school(11,False)
    for seed in b.SEEDS:
        net = b.Reader()
        net.load_state_dict(torch.load(Path(__file__).with_name("bind107")/f"reader{seed}.pt",weights_only=True))
        for mode in ("original","mixed"):
            if mode=="mixed":
                net = b.train(seed,x,mask,y)
                torch.save(net.state_dict(),root/f"reader{seed}.pt")
            trace = b.evaluate(net.eval(),z[128:],pad[128:],new[128:],judge)
            (root/f"{mode}{seed}.json").write_text(json.dumps(trace,indent=2))
            print(mode,seed,[(g,sum(c["read"]==c["values"] for c in trace if c["group"]==g),
                 sum(c["found"]==c["addresses"] for c in trace if c["group"]==g))
                 for g in ("action0","action1","need0","need1")],flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
