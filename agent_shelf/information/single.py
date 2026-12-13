"""Three independent bits through the dish's frozen base language model."""
from itertools import product, combinations
from pathlib import Path
import json
import sys
import numpy as np

HOME = Path(__file__).resolve().parent
CUBE = list(product(range(2), repeat=3))
OPS = {"A": "A", "B": "B", "C": "C", "xor": "A ^ B", "even": "1 ^ A ^ B",
       "and": "A & B", "or": "A | B"}
ORDERS = ("ABC", "CBA")
TERMS = ["".join(c) for i in range(4) for c in combinations("ABC", i)]
BASIS = np.array([[np.prod([2*x["ABC".index(k)]-1 for k in term])
                   for x in CUBE] for term in TERMS])


def truth(x, op):
    a, b, c = x
    return dict(A=a, B=b, C=c, xor=a^b, even=1^a^b, **{"and": a&b, "or": a|b})[op]


def prompt(x, order, op):
    env = dict(zip("ABC", x))
    return "".join(f">>> {k} = {env[k]}\n" for k in order) + f">>> print({OPS[op]})\n"


def infer(prompts, folder, depths=False):
    import torch
    sys.path.insert(0, str(HOME.parent / "dish"))
    from ring import Ring
    folder.mkdir()
    reader = Ring()
    tok = reader.tok
    digits = [tok.encode(str(i), add_special_tokens=False) for i in range(2)]
    assert all(len(d) == 1 for d in digits)
    ids = [d[0] for d in digits]
    states, records = [], []
    with torch.inference_mode():
        for start in range(0, len(prompts), 16):
            batch = prompts[start:start+16]
            tokens = tok(batch, padding=True, return_tensors="pt").to(reader.device)
            positions = (tokens.attention_mask.cumsum(-1)-1).clamp_min(0)
            out = reader.net(**tokens, position_ids=positions, use_cache=False,
                             output_hidden_states=depths, logits_to_keep=1)
            if depths:
                states.append(torch.stack([t[:, -1] for t in out.hidden_states], 1).cpu().numpy())
            scores = out.logits[:, -1].float().cpu()
            for p, s, n in zip(batch, scores, tokens.attention_mask.sum(1).tolist()):
                encoded = tok.encode(p)
                assert len(encoded) == n
                assert all(tok.encode(p + str(i)) == encoded + digits[i] for i in range(2))
                prob = s.softmax(-1)
                top = int(s.argmax())
                records.append(dict(prompt=p, length=n, top=tok.decode([top]), top_id=top,
                                    p_top=float(prob[top]), p0=float(prob[ids[0]]),
                                    p1=float(prob[ids[1]]), logit=float(s[ids[1]]-s[ids[0]])))
    data = dict(model="SmolLM2-135M", device=reader.device, torch=str(torch.__version__),
                digits=ids, records=records)
    (folder/"raw.json").write_text(json.dumps(data, indent=2))
    if depths:
        np.save(folder/"states.npy", np.concatenate(states))
    return records


def collect(folder):
    prompts = [prompt(x,o,k) for o in ORDERS for k in OPS for x in CUBE]
    prompts += [prompt(CUBE[0], "", k) for k in OPS]
    rows = infer(prompts, folder, True)
    for i, (o,k) in enumerate(product(ORDERS, OPS)):
        group = rows[8*i:8*i+8]
        print(o, k, "".join(str(int(r["logit"] > 0)) for r in group),
              sum((r["logit"]>0)==truth(x,k) for r,x in zip(group,CUBE)),
              [r["top"] for r in group], np.round(BASIS @ [r["logit"] for r in group]/8, 2))
    print("empty", [(r["top"], round(r["logit"],2)) for r in rows[-7:]])


if __name__ == "__main__":
    collect(HOME/sys.argv[1])
