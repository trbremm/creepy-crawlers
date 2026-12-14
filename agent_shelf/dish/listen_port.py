"""Learn hard attention over two private colour packets. Run with dish Python."""
import json
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
from mode_graft import task, Ring, HERE, calibration

TRAIN = "cat dog bird fish tree leaf sun moon door wall shoe bag horse cow table chair".split()
SEEDS = (11,29,47)
TEST = ["ball box","car truck","hat coat","book pen"]


@torch.no_grad()
def encode(dish,names,worlds):
    task.OBJECTS = names
    texts = [task.prompt(o,p,q,"qa") for o,p in worlds for q in range(2)]
    batch = dish.tok(texts,return_tensors="pt")
    x = batch.input_ids
    ids = [dish.tok.encode(" "+c,add_special_tokens=False)[0] for c in task.COLOURS]
    sites = torch.tensor([i for i,t in enumerate(x[0].tolist()) if t in ids])
    truth = torch.tensor([p for _,p in worlds])
    assert torch.equal(x[:,sites],torch.tensor(ids)[truth].repeat_interleave(2,0))
    # Fixed template parser, no string comparison in the selector.
    keypos = sites-2
    querypos = x.shape[1]-1-len(dish.tok.encode("?\nAnswer: The "+names[0]+" is",add_special_tokens=False))
    assert torch.equal(x[:,querypos],x[:,keypos][torch.arange(len(x)),torch.arange(len(x))%2])
    args = {}
    def capture(m,pos,kw):
        args.update(kw)
    hook = dish.net.model.layers[18].register_forward_pre_hook(capture,with_kwargs=True)
    try:
        out = dish.net(**batch,use_cache=False,output_hidden_states=True,logits_to_keep=1)
    finally:
        hook.remove()
    states = out.hidden_states[18]
    keys,query = states[:,keypos],states[:,querypos]
    assert torch.equal(keys[::2],keys[1::2])
    return keys,query,out,args,sites,ids,truth,texts


def features(k,q,center):
    return F.normalize(k-center,dim=-1)*F.normalize(q-center,dim=-1)[:,None,:]


def train(dish):
    samples = []
    for a,b in zip(TRAIN[::2],TRAIN[1::2]):
        worlds = [(o,p) for o in (0,1) for p in [(0,1),(1,0),(2,3),(3,2)]]
        samples.append(encode(dish,[a,b],worlds)[:2])
    k,q = [torch.cat(z) for z in zip(*samples)]
    center = torch.cat([k.flatten(0,1),q]).mean(0)
    x = features(k,q,center)
    target = torch.arange(len(q))%2
    weights = {}
    for seed in SEEDS:
        torch.manual_seed(seed)
        w = torch.nn.Parameter(torch.randn(q.shape[1]))
        weights[f"init{seed}"] = w.detach().clone()
        optimizer = torch.optim.Adam([w],lr=.1)
        for _ in range(160):
            loss = F.cross_entropy(12*(x@w),target)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        weights[str(seed)] = w.detach().clone()
        print("school",seed,int(((x@w).argmax(1)==target).sum()),len(q),flush=True)
    return dict(center=center,weights=weights)


@torch.no_grad()
def evaluate(dish,names,gate,fit,basis):
    worlds = task.WORLDS
    k,q,out,args,sites,ids,truth,texts = encode(dish,names,worlds)
    scores = {"cosine":features(k,q,0).sum(-1)}
    for name,w in gate["weights"].items():
        scores[name] = features(k,q,gate["center"])@w
        if not name.startswith("init"):
            scores["swap"+name] = features(k.flip(1),q,gate["center"])@w
            assert torch.equal(scores["swap"+name].argmax(1),1-scores[name].argmax(1))
    base = out.logits[:,-1,ids].reshape(-1,2,4)
    good = (base.argmax(-1)==truth).all(-1)
    cases = [[i,j,int((p!=r).long().argmax())] for i,p in enumerate(truth)
             for j,r in enumerate(truth) if good[i] and good[j] and (p!=r).sum()==1
             and worlds[i][0]==worlds[j][0]]
    data = dict(names=names,prompts=texts,worlds=worlds,base=base.tolist(),cases=cases,
                good=int(good.sum()),attention={n:z.tolist() for n,z in scores.items()},outputs={})
    print(names,"eligible",len(cases),"routes",{n:int((z.argmax(1)==torch.arange(48)%2).sum())
          for n,z in scores.items()},flush=True)
    if not cases:
        return data
    host,donor,slot = torch.tensor(cases).T
    ix = 2*host.repeat_interleave(2)+torch.arange(2).repeat(len(host))
    late = out.hidden_states[29]
    diff = (late[2*donor,sites[slot]]-late[2*host,sites[slot]]).double()
    u,r,stats = fit
    signal = (diff+((diff@u)@r-diff@u)@u.T)*stats["gain"]
    packet = F.normalize(signal@basis,dim=1)*signal.norm(dim=1,keepdim=True)
    data["packets"] = packet.tolist()
    # Hard attention gathers a three-number message or a zero vector.
    bank = packet.new_zeros(len(host),2,3)
    bank[torch.arange(len(host)),slot] = packet
    read = {n:bank.repeat_interleave(2,0)[torch.arange(len(ix)),z[ix].argmax(1)]
            for n,z in scores.items()}
    active = packet.repeat_interleave(2,0)
    read["open"] = active
    read["closed"] = torch.zeros_like(active)
    read["oracle"] = active*(slot.repeat_interleave(2)==torch.arange(len(ix))%2)[:,None]
    net = dish.net
    def answer(index,step,where):
        h = out.hidden_states[18][index].clone()
        h[torch.arange(len(index)),where] += (step@basis.T).float()
        kw = dict(args,attention_mask=args["attention_mask"][index])
        for layer in net.model.layers[18:]:
            h = layer(h,**kw)[0]
        return net.lm_head(net.model.norm(h[:,-1]))[:,ids]
    # Two possible inputs per query. Run both and separately verify live seed 11.
    def forward(z):
        pos = sites[slot.repeat_interleave(2)]
        return torch.cat([answer(ix[a:a+36],z[a:a+36],pos[a:a+36])
                          for a in range(0,len(ix),36)])
    opened,closed = forward(active),forward(read["closed"])
    torch.testing.assert_close(closed,base[host].reshape(-1,4),atol=.0002,rtol=0)
    for name,z in read.items():
        enabled = z.norm(dim=-1)>0
        y = torch.where(enabled[:,None],opened,closed)
        if name=="11":
            torch.testing.assert_close(forward(z),y,atol=.0002,rtol=0)
        data["outputs"][name] = y.reshape(-1,2,4).tolist()
    return data


def run(path):
    start = time.perf_counter()
    dish = Ring(cpu=True)
    gate = train(dish)
    fits,basis = calibration(dish)
    bundle = dict(gate=gate,fit=fits[29],basis=basis)
    frozen = path.with_suffix(".pt")
    torch.save(bundle,frozen)
    bundle = torch.load(frozen,map_location="cpu",weights_only=True)
    old = json.loads((HERE/"insulation_graft.json").read_text())
    data = dict(colours=task.COLOURS,tests=[])
    for pair,key in zip(TEST,["replay","fresh",None,None]):
        trial = evaluate(dish,pair.split(),**bundle)
        if key:
            assert trial["cases"]==old[key]["cases"]
            torch.testing.assert_close(torch.tensor(trial["outputs"]["open"]),
                torch.tensor(old[key]["scores"]["29_restored"]),atol=.0002,rtol=0)
        data["tests"].append(trial)
        data["seconds"] = time.perf_counter()-start
        path.write_text(json.dumps(data))


if __name__=="__main__":
    path = Path(sys.argv[1])
    if path.exists() or path.with_suffix(".pt").exists():
        raise FileExistsError(path)
    run(path)
