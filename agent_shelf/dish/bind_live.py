"""Run five fixed displays through the actual frozen block-13 interface."""
import json
from pathlib import Path
import torch
import bind as b
from ring import Ring,LAYER

ROOT = Path(__file__).with_name("bind107")


@torch.inference_mode()
def live(net,judge):
    dish = Ring(cpu=True)
    records = json.loads((ROOT/"11.json").read_text())
    rows = [records[i] for i in [0,1,2,3,5]]
    def forward(data):
        return dish.net(**data,position_ids=(data.attention_mask.cumsum(-1)-1).clamp_min(0),
                        output_hidden_states=True,use_cache=False,logits_to_keep=1)
    def inputs(text):
        return dish.tok(text,padding=True,return_tensors="pt")
    a,c = forward(inputs(["I choose to keep","I choose to repair"])).hidden_states[LAYER][:,-1]
    texts = [row["text"] for row in rows]
    data = inputs(texts*2)
    n = len(rows)
    observed = {}
    def connect(module,args):
        z = args[0].clone()
        mask = data.attention_mask[:n].bool()
        p,att,_ = net(b.features(z[:n],mask),mask)
        values = p.argmax(-1)+1
        vote = b.decide(judge,values)
        observed.update(values=values.tolist(),vote=vote.tolist(),
                        positions=(att.argmax(-1)-(mask.size(1)-mask.sum(1))[:,None]).tolist())
        z[:,-1] += vote.T.reshape(-1,1).sign()*(a-c)
        return (z,)+args[1:]
    handle = dish.net.model.layers[LAYER].register_forward_pre_hook(connect)
    try:
        scores = forward(data).logits[:,-1]
    finally:
        handle.remove()
    (k,),(r,) = [dish.tok.encode(w,add_special_tokens=False) for w in (" keep"," repair")]
    for i,row in enumerate(rows):

        # Compare absolute positions after removing left padding in the cache.
        cache_width = max(len(dish.tok.encode(x["text"])) for x in records)
        pad = cache_width-len(dish.tok.encode(row["text"]))
        row["address_ok"] = [j-pad for j in row["addresses"]]==observed["positions"][i]
        row["live"] = observed["values"][i]
        row["decision"] = observed["vote"][i]
        row["margin"] = [float(scores[j,k]-scores[j,r]) for j in (i,i+n)]
        row["top"] = [dish.tok.decode([int(scores[j].argmax())]) for j in (i,i+n)]
    return rows


if __name__=="__main__":
    net = b.Reader()
    net.load_state_dict(torch.load(ROOT/"reader11.pt",weights_only=True))
    print(json.dumps(live(net.eval(),b.needs.school(11,False)),indent=2))
