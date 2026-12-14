"""School 7 frozen diagnosis replay. Use the dish Python from repository root."""
import json
from pathlib import Path
import sys
import numpy as np
import torch
from ring import Ring, LAYER

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "information"))
import judge

SEED = 10273
AXES = {7: "firing gain", 5: "docking reach"}
MODES = ("off", "on", "reverse")


def case(seed, i, data, pilot=False):
    x = data["x"][i]
    # Each twenty-value summary ends with 12 means over cues and cells.
    activity = [float(x[j:j+12].mean()) for j in (18, 38)]
    return dict(seed=seed, row=int(i), code=int(data["diag"][i]),
                first=data["first"][i].tolist(), activity=activity,
                totals=data["pilot"][i,:2].sum(1).tolist(), show=pilot)


def prompt(c, order):
    a,b = c["first"]
    x,y = c["activity"]
    keep,repair = c["totals"]
    extra = f" Six trials: keep {keep} meals, repair {repair} meals." if c["show"] else ""
    choices = ("A: repair. B: keep.", "A: keep. B: repair.")[order]
    return (f"Maximize meals. Before change: {a} meals, neural activity {x:.5f}. "
            f"After: {b} meals, neural activity {y:.5f}.{extra} "
            f"Repair undoes the change and costs 0.05 meals per trial. {choices} Answer:")


@torch.inference_mode()
def decide(cases):
    dish = Ring(cpu=True)
    net,tok = dish.net,dish.tok
    labels = [tok.encode(t,add_special_tokens=False) for t in (" A"," B")]
    assert all(len(t)==1 for t in labels)
    ia,ib = [t[0] for t in labels]

    def forward(text, hidden=False):
        batch = tok(text, padding=True, return_tensors="pt")
        pos = (batch.attention_mask.cumsum(-1)-1).clamp_min(0)
        return net(**batch, position_ids=pos, use_cache=False,
                   output_hidden_states=hidden, logits_to_keep=1)

    vectors = {}
    for code,field in AXES.items():
        donors = [f"The crawler's {field} was {v}. Diagnosis:" for v in ("increased","decreased")]
        a,b = forward(donors,True).hidden_states[LAYER][:,-1]
        vectors[code] = a-b

    for start in range(0,len(cases),4):
        group = cases[start:start+4]
        texts = [prompt(c,j) for c in group for j in range(2)]
        v = torch.stack([vectors[c["code"]] for c in group]).repeat_interleave(2,0)

        def inject(module,args):
            x = args[0].clone()
            x[:,-1] += torch.cat([torch.zeros_like(v),v,-v])
            return (x,) + args[1:]

        hook = net.model.layers[LAYER].register_forward_pre_hook(inject)
        try:
            scores = forward(texts*3).logits[:,-1]
        finally:
            hook.remove()
        diff = (scores[:,ia]-scores[:,ib]).reshape(3,len(group),2)
        diff[:,:,1] *= -1
        for j,c in enumerate(group):
            c["margins"] = dict(zip(MODES,diff[:,j].tolist()))
            c["repair"] = {m:bool(sum(z)>0) for m,z in c["margins"].items()}
            c["repair"]["pilot"] = (c["totals"][1]-c["totals"][0])/6 > .05
        print("decided",start+len(group),flush=True)


def run():
    old = []
    for seed,rows in [(10111,[327,95]),(10199,[277,349])]:
        data = judge.load(judge.ROOT,seed)
        old.extend(case(seed,i,data,p) for p in (False,True) for i in rows)
    diag,x = judge.senses(SEED)
    obs = judge.worlds(SEED,diag,"observe")
    data = dict(diag=diag,x=x,**{k:np.array([r[k] for r in obs]) for k in ("first","pilot")})
    fresh = [case(SEED,i,data) for i in range(7,len(diag),8) if diag[i]==7]
    cases = old+fresh
    decide(cases)
    frozen = json.dumps(cases,allow_nan=False)
    cases = json.loads(frozen)
    test = np.array(judge.worlds(SEED,diag,"test"))
    for c in cases:
        seed,i = c["seed"],c["row"]
        if seed==10111:
            y = judge.load(judge.ROOT,seed)["outcome"][i]
        elif seed==10199:
            y = np.array(json.loads((judge.ROOT/"fresh.json").read_text())[i])
        else:
            y = test[i]
        c["meals"] = y[1:3].sum(1).tolist()
        c["scenes"] = y.shape[1]
    return cases


if __name__=="__main__":
    result = run()
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_suffix(".json")
    with path.open("x") as f:
        json.dump(result,f,indent=2)
