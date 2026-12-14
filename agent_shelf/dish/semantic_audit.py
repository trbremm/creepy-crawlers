"""Diagnostic only. Compare exact state transplants and forced off-topic reads."""
from pathlib import Path
import json
import sys
import time
import torch
from semantic_school import scores,span_vectors,Ring
from semantic_port import COLOURS

@torch.no_grad()
def audit(trace,checkpoint,path):
    start = time.perf_counter()
    if path.exists():
        raise FileExistsError(path)
    dish = Ring(cpu=True)
    data = json.loads(trace.read_text())
    rows = data["rows"]
    records,queries,hosts,donors = [],[],[],[]
    for t in data["tail"]:
        for n,(i,j,s) in enumerate(t["cases"]):
            if not (t["good"][i] and t["good"][j]):
                continue
            r,o = [rows[t["ix"][2*i+k]] for k in (s,1-s)]
            d = rows[t["ix"][2*j+s]]
            unrelated = dict(facts=r["facts"],q="What is the capital of France?")
            unrelated["text"] = " ".join(r["facts"])+"\nQuestion: "+unrelated["q"]+"\nAnswer: The capital of France is"
            queries.extend([r,o,unrelated])
            hosts.extend([r["text"],unrelated["text"]])
            donors.append(d["text"])
            records.append(dict(pair=t["pair"],case=[i,j,s],packet=t["packets"][n],
                                oracle=t["opened"][n][s],new=d["p"][s],other=r["p"][1-s],
                                other_open=t["opened"][n][1-s],base=t["closed"][n][s]))
    x = span_vectors(dish,queries)
    model = torch.load(checkpoint,weights_only=True)
    for k,v in scores(x,model).items():
        for r,z in zip(records,v.reshape(-1,3,2)):
            r.setdefault("scores",{})[k]=z.tolist()
    basis = torch.load(trace.with_name("listen_port.pt"),weights_only=True)["basis"]
    step = (torch.tensor([r["packet"] for r in records],dtype=torch.double)@basis.T).float()
    slot = torch.tensor([r["case"][2] for r in records])
    ids = [dish.tok.encode(" "+c,add_special_tokens=False)[0] for c in COLOURS]
    net = dish.net
    def forward(texts,change=None):
        x = dish.tok(texts,padding=True,return_tensors="pt")
        sites = torch.isin(x.input_ids,torch.tensor(ids)).nonzero()[:,1].view(-1,2)
        where = sites.gather(1,slot[:,None]).flatten()
        def hook(m,args):
            if change is not None:
                change(args[0],torch.arange(len(texts)),where,sites[:,1]+2)
        handle = net.model.layers[18].register_forward_pre_hook(hook)
        try:
            out = net(**x,use_cache=False,output_hidden_states=True,logits_to_keep=1)
        finally:
            handle.remove()
        return out.logits[:,-1],out.hidden_states[18],where
    donor,h,pos = forward(donors)
    def replace(x,i,p,end):
        assert torch.equal(pos,p)
        x[i,p] = h[i,p]
    def prefix(x,i,p,end):
        for j,e in enumerate(end):
            x[j,:e] = h[j,:e]
    def entire(x,i,p,end):
        # Entire pre-cut residual including the question, as an endpoint check.
        x.copy_(h)
    native = forward(hosts[::2],replace)[0][:,ids]
    facts = forward(hosts[::2],prefix)[0][:,ids]
    endpoint = forward(hosts[::2],entire)[0][:,ids]
    torch.testing.assert_close(endpoint,donor[:,ids],rtol=0,atol=.0002)
    def inject(x,i,p,end):
        x[i,p] += step
    restored = forward(hosts[::2],inject)[0][:,ids]
    torch.testing.assert_close(restored,torch.tensor([r["oracle"] for r in records]),rtol=0,atol=.0002)
    base = forward(hosts[1::2])[0].double().log_softmax(1)
    edited = forward(hosts[1::2],inject)[0].double().log_softmax(1)
    kl = (base.exp()*(base-edited)).sum(1)
    for i,r in enumerate(records):
        r.update(facts=facts[i].tolist(),native=native[i].tolist(),endpoint=endpoint[i].tolist(),kl=kl[i].item(),
                 top=[dish.tok.decode(int(z[i].argmax())) for z in (base,edited)])
    path.write_text(json.dumps(dict(records=records,seconds=time.perf_counter()-start)))
    print(len(records),time.perf_counter()-start)

if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
