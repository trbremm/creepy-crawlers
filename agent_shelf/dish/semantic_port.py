"""Frozen semantic address panel and live tail. From dish, use .venv Python."""
import itertools
import hashlib
import json
from pathlib import Path
import sys
import time
import torch
from torch.nn import functional as F
from listen_port import Ring, task, HERE, SEEDS

# noun, synonym/near equivalent, category, use, diagnostic predicate
SETS = [
    ("car","automobile","vehicle","one used for driving","needs petrol"),
    ("sofa","couch","furniture","one used for sitting","seats three people"),
    ("ship","vessel","watercraft","one used for sailing","floats at sea"),
    ("knife","blade","utensil","one used for cutting","has a sharp edge"),
    ("rabbit","bunny","animal","one that eats carrots","hops around"),
    ("drum","percussion instrument","instrument","one played with sticks","makes a rhythmic sound"),
    ("bike","bicycle","vehicle","one with pedals","has two wheels"),
    ("truck","lorry","vehicle","one that hauls freight","carries heavy cargo"),
    ("coat","jacket","garment","one worn in winter","keeps you warm"),
    ("cup","mug","container","one used for drinking","holds coffee"),
]
PAIRS = [(0,1),(2,3),(4,5),(6,8),(7,9)]
FORMS = ["literal","alias","category","indirect","clued_it","bare_it"]
COLOURS = task.COLOURS
def examples():
    for a,b in PAIRS+[(0,7),(6,7)]:
        near = (a,b) not in PAIRS
        for kind in FORMS:
            for order in [0,1]:
                pair = [SETS[a],SETS[b]][::1-2*order]
                full = kind=="category" and (a,b) in PAIRS[:3]
                for p in (list(itertools.permutations(range(4),2)) if full else [(0,1),(1,0)])+[(0,0)]:
                    facts = [f"The {v[0]} is {COLOURS[c]}." for v,c in zip(pair,p)]
                    for s,v in enumerate(pair):
                        phrase = "the "+v[FORMS.index(kind)] if kind in FORMS[:4] else "it"
                        cue = "It "+v[4]+". " if kind=="clued_it" else ""
                        question = cue+"What color is "+phrase+"?"
                        text = " ".join(facts)+"\nQuestion: "+question+"\nAnswer: "+phrase.capitalize()+" is"
                        # Preserve the original spelling inside the answer.
                        yield dict(pair=SETS[a][0]+"/"+SETS[b][0],near=near,kind=kind,
                                   order=order,p=p,s=s,full=full and p[0]!=p[1],
                                   facts=facts,q=question,text=text)

def score(k,q,gate):
    def unit(x,c):
        return F.normalize(x-c,dim=-1)
    def product(c):
        return unit(k,c)*unit(q,c)[:,None]
    x = product(gate["center"])
    return {"cos":product(0).sum(-1),"center":x.sum(-1),
            **{str(i):x@gate["weights"][str(i)] for i in SEEDS}}

@torch.no_grad()
def span_vectors(dish,rows):
    spans = sorted({" "+t for r in rows for t in r["facts"]+[r["q"]]})
    cache = {}
    for j in range(0,len(spans),32):
        chunk = spans[j:j+32]
        x = dish.tok(chunk,padding=True,return_tensors="pt")
        h = dish.net(**x,output_hidden_states=True,use_cache=False,logits_to_keep=1).hidden_states[18]
        for t,y,m in zip(chunk,h,x.attention_mask):
            cache[t] = y[m.bool()].mean(0)
    z = torch.stack([torch.stack([cache[" "+t] for t in r["facts"]+[r["q"]]]) for r in rows])
    return z

def isolated(dish,rows,gate):
    z = span_vectors(dish,rows)
    return score(z[:,:2],z[:,2],gate)

def ranges(r):
    text = r["text"]
    a,b = r["facts"]
    start = text.index(r["q"])
    return [(0,len(a)),(len(a)+1,len(a)+1+len(b)),(start,start+len(r["q"]))]

@torch.no_grad()
def panel(dish,rows,gate):
    for name,y in isolated(dish,rows,gate).items():
        for r,v in zip(rows,y):
            r["scores"] = r.get("scores",{}) | {"private_"+name:v.tolist()}
    for j in range(0,len(rows),32):
        chunk = rows[j:j+32]
        x = dish.tok([r["text"] for r in chunk],padding=True,return_offsets_mapping=True,return_tensors="pt")
        offsets = x.pop("offset_mapping")
        h = dish.net(**x,output_hidden_states=True,use_cache=False,logits_to_keep=1).hidden_states[18]
        pooled,marked = [],[]
        for r,y,off in zip(chunk,h,offsets.tolist()):
            spans = ranges(r)
            pooled.append(torch.stack([y[[i for i,(l,u) in enumerate(off) if u>start and l<end]].mean(0)
                                       for start,end in spans]))
            # Mark only the diagnostic arm, final subtoken of noun or referring expression.
            ends = [start+len(t.split(" is ")[0]) for (start,_),t in zip(spans,r["facts"])]
            ends.append(spans[-1][1]-1)
            marked.append(y[[next(i for i,(l,u) in enumerate(off) if l<e<=u) for e in ends]])
        for label,z in [("pool",torch.stack(pooled)),("mark",torch.stack(marked))]:
            for name,y in score(z[:,:2],z[:,2],gate).items():
                for r,v in zip(chunk,y):
                    r["scores"][label+"_"+name] = v.tolist()

def run(path,cache=None):
    start = time.perf_counter()
    if path.exists():
        raise FileExistsError(path)
    dish = Ring(cpu=True)
    file = HERE/"listen_port.pt"
    bundle = torch.load(file,weights_only=True,map_location="cpu")
    rows = list(examples())
    data = dict(source=hashlib.sha256(file.read_bytes()).hexdigest(),rows=rows,tail=[])
    def save():
        data["seconds"] = time.perf_counter()-start
        path.write_text(json.dumps(data))
        print(len(rows),len(data["tail"]),data["seconds"],flush=True)
    if cache:
        saved = json.loads(cache.read_text())
        assert len(rows)==len(saved)
        for r,v in zip(rows,saved):
            r["scores"] = v["scores"]
            assert json.loads(json.dumps(r))==v
    else:
        panel(dish,rows,bundle["gate"])
    save()
    for pair in sorted({r["pair"] for r in rows if r["full"]}):
        ix = [i for i,r in enumerate(rows) if r["full"] and r["pair"]==pair]
        data["tail"].append(tail(dish,rows,ix,bundle))
        save()


@torch.no_grad()
def tail(dish,rows,ix,bundle):
    net = dish.net
    batch = dish.tok([rows[i]["text"] for i in ix],padding=True,return_tensors="pt")
    ids = [dish.tok.encode(" "+c,add_special_tokens=False)[0] for c in COLOURS]
    sites = torch.isin(batch.input_ids,torch.tensor(ids)).nonzero()[:,1].view(-1,2)
    truth = torch.tensor([rows[i]["p"] for i in ix[::2]])
    assert torch.equal(batch.input_ids.gather(1,sites),torch.tensor(ids)[truth.repeat_interleave(2,0)])
    args = {}
    def capture(m,pos,kw):
        args.update(kw)
    hook = net.model.layers[18].register_forward_pre_hook(capture,with_kwargs=True)
    try:
        out = net(**batch,use_cache=False,output_hidden_states=True,logits_to_keep=1)
    finally:
        hook.remove()
    base = out.logits[:,-1,ids].view(-1,2,4)
    good = (base.argmax(-1)==truth).all(-1)
    cases = [[i,j,int((p!=r).long().argmax())] for i,p in enumerate(truth)
             for j,r in enumerate(truth) if (p!=r).sum()==1 and i//12==j//12]
    assert len(cases)==96
    # Keep first donor per host and slot, plus all eligible edits.
    chosen = [c for n,c in enumerate(cases) if (n==0 or cases[n-1][::2]!=c[::2]) or (good[c[0]] and good[c[1]])]
    host,donor,slot = torch.tensor(chosen).T
    late = out.hidden_states[29]
    diff = (late[2*donor,sites[2*donor,slot]]-late[2*host,sites[2*host,slot]]).double()
    u,rot,stats = bundle["fit"]
    basis = bundle["basis"]
    signal = (diff+((diff@u)@rot-diff@u)@u.T)*stats["gain"]
    packet = F.normalize(signal@basis,dim=1)*signal.norm(dim=1,keepdim=True)
    step = (packet@basis.T).float()
    torch.testing.assert_close(step.double().norm(dim=1),signal.norm(dim=1))
    def forward(index,z,where):
        parts = []
        for a in range(0,len(index),24):
            sl = slice(a,a+24)
            idx = index[sl]
            h = out.hidden_states[18][idx].clone()
            h[torch.arange(len(idx)),sites[idx,where[sl]]] += z[sl]
            kw = dict(args,attention_mask=args["attention_mask"][idx])
            for layer in net.model.layers[18:]:
                h = layer(h,**kw)[0]
            parts.append(net.lm_head(net.model.norm(h[:,-1]))[:,ids])
        return torch.cat(parts)
    idx = 2*host.repeat_interleave(2)+torch.arange(2).repeat(len(host))
    active = step.repeat_interleave(2,0)
    where = slot.repeat_interleave(2)
    opened = forward(idx,active,where)
    closed = forward(idx,active*0,where)
    torch.testing.assert_close(closed,base[host].reshape(-1,4),atol=.0002,rtol=0)
    pick = torch.tensor([rows[ix[i]]["scores"]["private_cos"] for i in idx]).argmax(1)
    live = forward(idx,active*(pick==where)[:,None],where)
    torch.testing.assert_close(live,torch.where((pick==where)[:,None],opened,closed),atol=.0002,rtol=0)
    return dict(pair=rows[ix[0]]["pair"],ix=ix,base=base.tolist(),good=good.tolist(),
                cases=chosen,packets=packet.tolist(),opened=opened.view(-1,2,4).tolist(),
                closed=closed.view(-1,2,4).tolist(),live=live.view(-1,2,4).tolist(),
                reverse=forward(2*host+slot,-step,slot).tolist(),
                wrong_site=forward(2*host+slot,step,1-slot).tolist())

if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
