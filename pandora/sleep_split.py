"""Evaluate the frozen split of each disputed sensory address before new feedback."""
import json
import sys
import numpy as np
from volumes.disagreement import DisputeSleeper
from volumes.sleep_split import SplitMemory
from .split_train import ROOT,PRIOR,FRESH,REPEAT,recipe,sleep_split
from .sleep_compare import restore
from .sleep_train import disconnect
from .grain import save

ARMS = ("original","pool","early","late","pressure","shuffle","exchange","move")


def fork(board,seed,swap):
    folder = ROOT/"checkpoints"
    file = folder/f"{seed}_{swap}_288.npz"
    reader,c = restore(board,file,DisputeSleeper)
    with np.load(file,allow_pickle=False) as cp:
        if (seed,c["target"]) in REPEAT:
            with np.load(PRIOR/"checkpoints"/file.name,allow_pickle=False) as parent:
                for k in parent.files:
                    assert np.array_equal(parent[k],cp[k]),(seed,k)
        n = int(cp["seen"][0])
        assert n==285
        train = cp["episodes"][:n]
        contexts = cp["contexts"][:n]
    return reader,train,contexts


def school(board,r,train,context):
    law = board["quiet"]["competition"]
    models = {}
    for arm in ("early","late","pressure","shuffle"):
        m = SplitMemory(r,law,arm)
        m.sleep(train,context,np.random.default_rng(1168) if arm=="shuffle" else None)
        models[arm] = m
    return models


def answers(models,a,x):
    outputs = {}
    for arm in ARMS:
        m = models.get(arm,models["late"])
        if arm=="move":
            changed = x.copy()
            for address in np.unique(a,axis=0):
                mask = (a==address).all(axis=1)
                changed[mask,19:] = np.roll(x[mask,19:],1,axis=0)
            outputs[arm] = m.predict(a,changed)[0]
        else:
            outputs[arm] = m.predict(a,x,arm)[0]
    return outputs


def later(seed,swap):
    with np.load(ROOT/"checkpoints"/f"{seed}_{swap}_435.npz",allow_pickle=False) as cp:
        assert int(cp["seen"][0])==432
        # The 288-slot register wraps. Rows 288..431 occupy slots 0..143.
        return cp["episodes"][:144],cp["contexts"][:144]


def evaluate(board,seed,swap):
    r,train,context = fork(board,seed,swap)
    models = school(board,r,train,context)
    training = answers(models,train[:,:5],context)
    test,x = later(seed,swap)
    a = test[:,:5]
    output = answers(models,a,x)
    active = models["late"].predict(a,x)[1]
    truth = test[:,5:] @ r.axis.T
    errors = {k:(v-truth)**2 for k,v in output.items()}
    y = train[:,5:] @ r.axis.T
    in_sample = {k:float(np.mean((training[k]-y)**2)) for k in ("pool","late","early","pressure")}
    seen = np.array([tuple(row) in models["late"].maps for row in a])
    groups = {"all":np.ones(len(test),bool),"inspect":a[:,4]==1,"skip":a[:,4]==0,
              "split":active,"seen":seen,"first":np.arange(len(test))<72,
              "second":np.arange(len(test))>=72}
    summary = {}
    for key,mask in groups.items():
        summary[key] = dict(n=int(mask.sum()),sse={k:float(v[mask].sum()) for k,v in errors.items()})
    details = []
    for address,m in models["late"].maps.items():
        mask = (a==address).all(axis=1)
        ix = (train[:,:5]==address).all(axis=1)
        details.append(dict(address=list(address),train=int(ix.sum()),test=int(mask.sum()),
            sites=int(m["active"].sum()),pressure_patterns=len(np.unique(context[ix,19:],axis=0)),
            mse={k:float(v[mask].mean()) for k,v in errors.items()} if mask.any() else {}))
    return dict(seed=seed,swap=swap,summary=summary,details=details,training=in_sample,
                lost=int((~seen).sum()),sites=len(r.axis))


def show(rows):
    for group in rows[0]["summary"]:
        den = sum(r["summary"][group]["n"]*(1 if group=="split" else r["sites"]) for r in rows)
        print(group,den,*(round(sum(r["summary"][group]["sse"][k] for r in rows)/den,7)
                          for k in ARMS) if den else [])
    print("training",{k:float(np.mean([r["training"][k] for r in rows])) for k in rows[0]["training"]})
    for k in ("early","late","pressure"):
        print(k,"wins vs pool",sum(r["summary"]["all"]["sse"][k]<r["summary"]["all"]["sse"]["pool"] for r in rows))


def run():
    disconnect()
    card = recipe()
    board = sleep_split.grow(card)
    report = dict(genome=card)
    for name,cases in (("fresh",FRESH),("repeat",REPEAT)):
        report[name] = [evaluate(board,seed,swap) for seed,_ in cases for swap in (0,1)]
        print(name,*ARMS)
        show(report[name])
    return report


if __name__=="__main__":
    report = run()
    path = ROOT/"results.json"
    if "--check" in sys.argv:
        assert json.loads(path.read_bytes())==report
    else:
        save(path,report)
