"""One-query routing with supplied sentence boundaries. No marked words."""
import json
from pathlib import Path
import sys
import time
import torch
from torch.nn import functional as F
from semantic_port import span_vectors, Ring, SEEDS, FORMS

TRAIN = [
    ("dog","hound","animal","one that barks","wags its tail"),
    ("boat","vessel","watercraft","one used for sailing","floats on water"),
    ("hat","cap","garment","one worn on a head","shades your eyes"),
    ("piano","keyboard","instrument","one with many keys","plays music"),
    ("bed","cot","furniture","one for sleeping","has a mattress"),
    ("apple","fruit","food","one that grows on trees","tastes sweet"),
    ("pen","biro","writing tool","one for taking notes","contains ink"),
    ("bus","coach","vehicle","one used for commuting","stops for passengers")]
TEST = [
    ("plane","aircraft","vehicle","one used for flying","lands at airports"),
    ("desk","workstation","furniture","one for studying","has drawers"),
    ("snake","serpent","reptile","one that slithers","sheds its skin"),
    ("shovel","spade","tool","one used for digging","moves soil"),
    ("violin","fiddle","instrument","one played with a bow","has strings"),
    ("pot","saucepan","cookware","one used for boiling","sits on a stove"),
    ("scarf","muffler","clothing","one worn around the neck","keeps your neck warm"),
    ("rose","blossom","flower","one that blooms","has thorns")]

def stimuli(items):
    for a,b in zip(items[::2],items[1::2]):
        for kind in FORMS:
            for order in range(2):
                for colours in [("red","blue"),("blue","red"),("red","red")]:
                    facts = [f"The {adj}{v[0]} is {c}." for adj,v,c in zip(
                        ("small ","") if a[0] in ("dog","bed","plane","violin") else ("","large "),
                        (a,b),colours)][::1-2*order]
                    for s,v in enumerate((a,b)[::1-2*order]):
                        ref = "the "+v[FORMS.index(kind)] if kind in FORMS[:4] else "it"
                        cue = "It "+v[4]+". " if kind=="clued_it" else ""
                        yield dict(pair=a[0]+"/"+b[0],kind=kind,order=order,s=s,facts=facts,
                                   q=cue+"What color is "+ref+"?",colours=colours)

def features(z,center):
    k,q = z[:,:2],z[:,2]
    ck,cq = center
    return F.normalize(k-ck,dim=-1)*F.normalize(q-cq,dim=-1)[:,None]

def fit(z,labels):
    center = (z[:,:2].mean((0,1)),z[:,2].mean(0))
    x = features(z,center)
    weights = {}
    for seed in SEEDS:
        torch.manual_seed(seed)
        w = torch.nn.Parameter(torch.randn(x.shape[-1]))
        weights["init"+str(seed)] = w.detach().clone()
        opt = torch.optim.Adam([w],lr=.1)
        for _ in range(160):
            loss = F.cross_entropy(12*(x@w),labels)
            opt.zero_grad()
            loss.backward()
            opt.step()
        weights[str(seed)] = w.detach().clone()
    return dict(center=center,weights=weights)

def scores(z,bundle):
    x = features(z,bundle["center"])
    return dict(raw=features(z,(0,0)).sum(-1),center=x.sum(-1),
                **{n:x@w for n,w in bundle["weights"].items()})

def run(path):
    start = time.perf_counter()
    pt = path.with_suffix(".pt")
    if pt.exists() or path.exists():
        raise FileExistsError(path)
    dish = Ring(cpu=True)
    train = [r for r in stimuli(TRAIN) if r["kind"]!="bare_it"]
    test = list(stimuli(TEST))
    x = span_vectors(dish,train)
    y = torch.tensor([r["s"] for r in train])
    torch.save(fit(x,y),pt)
    bundle = torch.load(pt,weights_only=True)
    school = {k:int((v.argmax(1)==y).sum()) for k,v in scores(x,bundle).items()}
    z = span_vectors(dish,test)
    for name,val in scores(z,bundle).items():
        for r,v in zip(test,val):
            r.setdefault("scores",{})[name] = v.tolist()
    path.write_text(json.dumps(dict(train=school,n=len(train),rows=test,seconds=time.perf_counter()-start)))
    print(school,time.perf_counter()-start)

if __name__=="__main__":
    run(Path(sys.argv[1]))
