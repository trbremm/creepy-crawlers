"""Frozen Smol states for an interface school. Only the evaluator sees offsets."""
from pathlib import Path
import random
import sys
import torch
from ring import Ring,LAYER

A = ("keep","repair")
B = ("meals","safe days")


def table(digits,order=0,fields=(0,0),group="train",transpose=False):
    text = ""
    values, offsets = [0]*4,[0]*4
    for i in range(2):
        a = i ^ order
        text += (B if transpose else A)[a]+": "
        for j in range(2):
            b = j ^ fields[i]
            k = 2*b+a if transpose else 2*a+b
            values[k] = digits[2*i+j]
            offsets[k] = len(text)
            text += str(values[k])+" "+(A if transpose else B)[b]+(", " if j==0 else ". ")
    return dict(text=text+"I choose to",values=values,offsets=offsets,group=group)


def corpus():
    rng = random.Random(107)
    test = []
    for i in range(12):
        d = [8,2,3,7] if not i else rng.sample(range(1,10),4)
        for a,b in [(0,0),(1,0),(0,1),(1,1)]:
            test.append(table(d,a,(b,b),"swap"))
        test.append(table(d,0,(0,1),"one_row"))
        changed = d.copy()
        changed[0] = 1 if d[0]>d[2] else 9
        if changed[0]==d[2]:
            changed[0] = 9 if d[2]==1 else 1
        test.append(table(changed,group="edit"))
        test.append(table(rng.sample(range(1,10),4),i%2,(i//2%2,)*2,"transpose",True))
    train = []
    seen = {tuple(sorted(row["values"])) for row in test}
    while len(train)<256:
        d = rng.choices(range(1,10),k=4)
        if tuple(sorted(d)) not in seen:
            train.append(table(d,rng.randrange(2),rng.choice([(0,0),(1,1),(1,0)])))
    return train+test


@torch.inference_mode()
def collect(path, rows=None):
    dish = Ring(cpu=True)
    rows = corpus() if rows is None else rows
    batch = dish.tok([r["text"] for r in rows],padding=True,return_offsets_mapping=True,return_tensors="pt")
    for row,spans in zip(rows,batch.pop("offset_mapping").tolist()):
        row["addresses"] = [next(j for j,(a,b) in enumerate(spans) if a<=p<b) for p in row.pop("offsets")]
    states = []
    # Stop at the input to block 13 to avoid running the unused suffix.
    class Captured(Exception):
        pass
    def capture(module,args):
        states.append(args[0].clone())
        raise Captured
    handle = dish.net.model.layers[LAYER].register_forward_pre_hook(capture)
    try:
        for i in range(0,len(rows),16):
            inputs = {k:v[i:i+16] for k,v in batch.items()}
            try:
                dish.net(**inputs,position_ids=(inputs["attention_mask"].cumsum(-1)-1).clamp_min(0),
                         use_cache=False,logits_to_keep=1)
            except Captured:
                pass
    finally:
        handle.remove()
    x = torch.cat(states)
    print(x.shape)
    if path is None:
        return rows,x,batch.attention_mask.bool()
    with path.open("xb") as f:
        torch.save((rows,x,batch.attention_mask.bool()),f)


if __name__=="__main__":
    collect(Path(sys.argv[1]))

