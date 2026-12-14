"""Can the dish read a need or a judgement? Run with the dish Python."""
import itertools
import json
from pathlib import Path
import sys
import torch
from ring import Ring, LAYER, rotate

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"information"))
import needs

TRAIN = [(1,5),(2,6),(3,7),(4,8),(5,9),(1,7),(3,9),(2,5),(6,9)]
TEST = [(2,8),(1,6),(3,8),(4,9),(1,4),(5,8)]
WORDS = ("keep","repair")


def tables(pairs):
    rows = []
    for i,(lo,hi) in enumerate(pairs):
        for f,s,order in itertools.product(range(2),repeat=3):
            values = [[hi if winner==a else lo for winner in (f,s)] for a in range(2)]
            text = " ".join(f"{WORDS[a]}: {values[a][0]} meals, {values[a][1]} safe days."
                            for a in (order,1-order))+" I choose to"
            rows.append(dict(pair=i,order=order,text=text,values=values,winners=[f,s]))
    return rows


def unit(x):
    return torch.nn.functional.normalize(x.double(),dim=-1)


def fit(x,y):
    z = unit(x)
    return z.T @ torch.linalg.solve(z@z.T + .001*torch.eye(len(z)), y.double())


@torch.inference_mode()
def run(judge):
    dish = Ring(cpu=True)
    net,tok = dish.net,dish.tok
    layer = net.model.layers[LAYER]
    labels = [tok.encode(" "+w,add_special_tokens=False) for w in WORDS]
    assert all(len(t)==1 for t in labels)
    k,r = [t[0] for t in labels]

    def forward(texts):
        batch = tok(texts,padding=True,return_tensors="pt")
        return net(**batch,position_ids=(batch.attention_mask.cumsum(-1)-1).clamp_min(0),
                   use_cache=False,output_hidden_states=True,logits_to_keep=1)

    def inputs(rows):
        texts = [row["text"] for row in rows]
        batch = tok(texts,padding=True,return_tensors="pt",return_offsets_mapping=True)
        pos = []
        for row,offsets in zip(rows,batch.offset_mapping.tolist()):
            ids = [j for j,(a,b) in enumerate(offsets) if row["text"][a:b].strip().isdigit()]
            if row["order"]:
                ids = ids[len(ids)//2:]+ids[:len(ids)//2]
            pos.append(ids)
        return texts,torch.tensor(pos)

    def local(h,pos):
        return h[torch.arange(len(pos))[:,None],pos]

    train,test = tables(TRAIN),tables(TEST)
    x,y = [],[]
    for chunk in range(0,len(train),12):
        rows = train[chunk:chunk+12]
        texts,pos = inputs(rows)
        assert pos.shape[1]==4
        x.append(local(forward(texts).hidden_states[LAYER],pos).flatten(0,1))
        y.extend(row["values"] for row in rows)
    reader = fit(torch.cat(x),torch.tensor(y).reshape(-1)-5)

    def decode(h,pos):
        return (unit(local(h,pos))@reader + 5).float().reshape(len(pos),2,-1)

    simple = [dict(text=f'Choose the option giving more meals. '+ ' '.join(
        f'{WORDS[a]} gives {8 if a==winner else 2} meals.' for a in (order,1-order))+
        ' The best option is to',order=order,winner=winner)
        for winner,order in itertools.product(range(2),repeat=2)]
    texts,pos = inputs(simple)
    out = forward(texts)
    values = decode(out.hidden_states[LAYER],pos).squeeze(-1)
    for i,row in enumerate(simple):
        row.update(decoded=values[i].tolist(),native=int(out.logits[i,-1,r]>out.logits[i,-1,k]),
                   read=int(values[i].argmax()))
    print("calibration",simple,flush=True)
    result = dict(calibration=simple)
    if any(c["read"]!=c["winner"] for c in simple):
        return result

    h = forward(["I need food.","I need safety.","I choose to keep","I choose to repair"]).hidden_states[LAYER][:,-1]
    action = h[2]-h[3]
    need = unit(h[0]-h[1]).float()*action.norm()
    profiles = needs.PROFILES[:2]

    def measure(rows,testing):
        texts,pos = inputs(rows)
        modes = ["raw","judge"] + (["off","raw90","judge90"] if testing else [])
        n = len(rows)
        def hook(module,args):
            z = args[0].clone()
            scores = decode(z[:n],pos)
            d = torch.zeros(n,5)
            d[:,:2] = (scores[:,0]-scores[:,1])/8
            vote = needs.scores(judge,d,profiles)
            for i,row in enumerate(rows):
                row.update(decoded=scores[i].tolist(),vote=vote[i].tolist())
            for j,m in enumerate(modes):
                v = need if m.startswith("raw") else action
                if m.endswith("90"):
                    v = rotate(v,90)
                for q in range(2):
                    if m=="off":
                        continue
                    sign = (1-2*q) if m.startswith("raw") else vote[:,q,None].sign()
                    start = (2*j+q)*n
                    z[start:start+n,-1] += sign*v
            return (z,)+args[1:]
        handle = layer.register_forward_pre_hook(hook)
        try:
            out = forward(texts*(2*len(modes)))
        finally:
            handle.remove()
        native = (out.logits[:,-1,k]-out.logits[:,-1,r]).reshape(len(modes),2,n)
        for i,row in enumerate(rows):
            row["native"] = {m:native[j,:,i].tolist() for j,m in enumerate(modes)}
        states = out.hidden_states[-1][:,-1].reshape(len(modes),2,n,-1)
        return {m:states[j].transpose(0,1).clone() for j,m in enumerate(modes)}

    weights = {}
    chunks = [measure(train[i:i+8],False) for i in range(0,len(train),8)]
    target = 1-2*torch.tensor([row["winners"] for row in train]).flatten()
    for mode in ("raw","judge"):
        weights[mode] = fit(torch.cat([c[mode] for c in chunks]).flatten(0,1),target)
    print("readers frozen",flush=True)
    for start in range(0,len(test),4):
        rows = test[start:start+4]
        states = measure(rows,True)
        for i,row in enumerate(rows):
            for m,w in weights.items():
                row[m] = {key:(unit(states[src][i])@w).tolist()
                          for key,src in (("on",m),("off","off"),("rotated",m+"90"))}
                row[m]["reverse"] = row[m]["on"][::-1]
        print("scored",start+len(rows),flush=True)
    return dict(result,train=TRAIN,test=TEST,rows=test)


if __name__=="__main__":
    judge = needs.school(11,False)
    result = run(judge)
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_suffix(".json")
    with path.open("x") as f:
        json.dump(result,f,indent=2)
