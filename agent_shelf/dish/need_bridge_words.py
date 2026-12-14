"""Replay saved votes with unrestricted vocabulary on one crossed table."""
from pathlib import Path
import json
import torch
from ring import Ring, LAYER


@torch.inference_mode()
def replay():
    dish = Ring(cpu=True)
    net,tok = dish.net,dish.tok
    rows = json.loads(Path(__file__).with_name("need_bridge.json").read_text())["rows"][2:4]
    def forward(texts):
        batch = tok(texts,padding=True,return_tensors="pt")
        return net(**batch,position_ids=(batch.attention_mask.cumsum(-1)-1).clamp_min(0),
                   use_cache=False,output_hidden_states=True,logits_to_keep=1)
    donors = ["I need food.","I need safety.","I choose to keep","I choose to repair"]
    h = forward(donors).hidden_states[LAYER][:,-1]
    cases = [(row,q,d) for row in rows for q in range(2) for d in (1,0,-1)]
    signs = torch.tensor([d*row["vote"][q] for row,q,d in cases]).sign()
    def inject(module,args):
        x = args[0].clone()
        x[:,-1] += signs[:,None]*(h[2]-h[3])
        return (x,)+args[1:]
    hook = net.model.layers[LAYER].register_forward_pre_hook(inject)
    try:
        logits = forward([row["text"] for row,q,d in cases]).logits[:,-1]
    finally:
        hook.remove()
    output = []
    for (row,q,d),scores in zip(cases,logits):
        desired = (" keep"," repair")[row["winners"][q]]
        idx, = tok.encode(desired,add_special_tokens=False)
        output.append(dict(order=row["order"],need=("food","safety")[q],wire=d,
                           target=desired,top=tok.decode([int(scores.argmax())]),
                           rank=1+int((scores>scores[idx]).sum())))
    return output


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))
