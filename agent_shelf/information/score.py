"""Offline measurements on exhaustive uniform cubes. No model loads."""
from collections import Counter
import json
from itertools import product
from math import log2
import numpy as np
from single import HOME, CUBE, OPS, ORDERS, BASIS, TERMS, truth, prompt
import mood
import ladder
import pair


def entropy(values):
    freq = Counter(values)
    return sum(-n/len(values)*log2(n/len(values)) for n in freq.values())


def info(a,b):
    return entropy(a)+entropy(b)-entropy(list(zip(a,b)))


def read(name, prompts):
    rows = json.loads((HOME/name/"raw.json").read_text())["records"]
    if [r["prompt"] for r in rows] != list(prompts):
        raise ValueError(f"prompt mismatch in {name}")
    for r in rows:
        np.testing.assert_allclose(np.log(r["p1"]/r["p0"]), r["logit"], atol=1e-5)
    return rows


def cube(rows, op):
    assert len(rows)==8 and len({r["length"] for r in rows})==1
    z = np.array([r["logit"] for r in rows])
    y = [int(v>0) for v in z]
    t = [truth(x,op) for x in CUBE]
    free = [r["top"] for r in rows]
    return dict(length=rows[0]["length"], hits=sum(a==b for a,b in zip(y,t)),
                target=t, bits=y, logit=z.tolist(), free=free,
                free_hits=sum(a==str(b) for a,b in zip(free,t)),
                digit_mass=np.mean([r["p0"]+r["p1"] for r in rows]),
                information={k:info(y,[truth(x,k) for x in CUBE]) for k in OPS},
                target_bits=info(y,t), free_target_bits=info(free,t),
                flips={k:sum(y[i]!=y[i^m] for i in range(8))//2 for k,m in zip("ABC",[4,2,1])},
                contrast=dict(zip(TERMS, BASIS@z/8)))


def one():
    rows = read("single1", [prompt(x,o,k) for o in ORDERS for k in OPS for x in CUBE]
                + [prompt(CUBE[0], "", k) for k in OPS])
    h = np.load(HOME/"single1/states.npy").astype(float)
    report = {}
    for i, (o,k) in enumerate(product(ORDERS,OPS)):
        r = cube(rows[8*i:8*i+8], k)
        # Exact vector-valued Walsh decomposition of the final prompt position.
        effect = np.einsum("ji,ild->jld", BASIS, h[8*i:8*i+8])/8
        energy = np.sum(effect[1:]**2, axis=2)
        r["layers"] = dict(zip(TERMS[1:],energy.tolist()))
        report[o+"_"+k] = r
    return dict(cubes=report, empty=dict(zip(OPS, rows[-7:])))


def histories(single):
    rows = read("mood1", mood.contexts())
    out = {}
    for i, (w,last,d,k) in enumerate(product(range(2), range(2), range(2), "BA")):
        out[f"{w}{last}{d}{k}"] = cube(rows[8*i:8*i+8],k)
    for k,i in zip("BA",[128,136]):
        r = cube(rows[i:i+8], k)
        out["reset"+k] = float(np.max(np.abs(np.subtract(r["logit"],single["ABC_"+k]["logit"]))))
    return out


def series():
    rows = read("ladder1", ladder.prompts())
    return {s:cube(rows[i*8:i*8+8],"B") for i,s in enumerate(ladder.conditions())}


def receiver(source, systems):
    replies = []
    for key, q, _ in source(None):
        result = []
        for i, system in enumerate(systems):
            r = json.loads((HOME/"pair1"/f"{key}-{i}.json").read_text())
            expected = (f"<|im_start|>system\n{system}<|im_end|>\n"
                        f"<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")
            if r["prompt"]!=expected or r["grammar"]!=pair.GRAM or r["raw"] not in ("0","1"):
                raise ValueError(key)
            result.append(int(r["raw"]))
        replies.append(result)
    return np.array(replies)


def joins(single):
    rows = read("pair1",pair.smol_prompts())
    q = receiver(pair.scenes,pair.SYS)
    qw = receiver(pair.wires,pair.SYS[2:])[:,0]
    sw = np.array([int(r["logit"]>0) for r in rows[16:]])
    normal = np.array([single["ABC_"+k]["logit"] for k in "AB"]).T
    moved = np.array([cube(rows[8:16],"A")["logit"],cube(rows[:8],"B")["logit"]]).T
    a,b,_ = np.array(CUBE).T
    target = a^b
    facts = np.stack([a,b],axis=1)
    reports = {}
    for name,p in {"true":facts, "smol":(normal>0).astype(int),
                   "last":(moved>0).astype(int), "qwen":q[:,:2],
                   "splitSA":np.column_stack([normal[:,0]>0,q[:,1]]),
                   "splitSB":np.column_stack([q[:,0],normal[:,1]>0])}.items():
        code = 2*p[:,0]+p[:,1]
        r = dict(message=code.tolist(), joint_bits=entropy(code), xor_bits=info(code,target),
                 fact_hits=(p==facts).sum(0).tolist(),
                 max_xor_hits=sum(max(Counter(target[code==v]).values()) for v in set(code)))
        for key,y in [("python",p[:,0]^p[:,1]), ("qwen",qw[code]), ("smol",sw[code])]:
            r[key] = dict(bits=y.tolist(), hits=int(sum(y==target)), xor_bits=info(y,target))
        reports[name] = r
    # Compare preservation of the pair and of its relation under symmetric operations.
    ops = {}
    for name,signal in [("hard", (normal>0).astype(float)), ("moved", (moved>0).astype(float)),
                        ("soft",np.tanh(normal/2)), ("soft_last",np.tanh(moved/2)),
                        ("qwen",q[:,:2].astype(float))]:
        l,r = signal.T
        for key,v in [("average",(l+r)/2),("difference",l-r),("product",l*r)]:
            # For soft events only score sign. Unique floats can identify every input.
            z = np.sign(v) if name.startswith("soft") else v
            ops[name+"_"+key] = dict(values=v.tolist(), ab_bits=info(z,2*a+b),
                                     xor_bits=info(z,target))
    return dict(routes=reports, operations=ops, qwen_direct=q.tolist(),
                qwen_wire=qw.tolist(), smol_wire=sw.tolist(), moved_logits=moved.tolist())


if __name__ == "__main__":
    s = one()
    result = dict(single=s, mood=histories(s["cubes"]), ladder=series(), pair=joins(s["cubes"]))
    print(json.dumps(result, indent=2, allow_nan=False))
