"""School 6. Paired activity, signed edits and one-shot repair."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from apprentice import HOME, FIELDS, simulate

ROOT=HOME/"diagnosis1"
SEEDS=(11,29,47)
CELLS=4*12*32
PORTS=json.loads((HOME/"apprentice1/plan.json").read_text())["language"]["ports"]


def node(mode,parents,choices=None,**options):
    data=json.dumps(dict(mode=mode,parents=parents,choices=choices,**options)).encode()
    return subprocess.check_output(["node",str(HOME/"diagnose.cjs")],input=data)


def parents(seed):
    x=np.random.default_rng(seed).uniform(.18,.82,(40 if seed in (9900,9902) else 48,4))
    return simulate(PORTS,x,"freeze")


def collect(root):
    root.mkdir(exist_ok=True)
    for seed in (*SEEDS,9900):
        group=parents(seed)
        raw=node("probe" if seed==9900 else "train",group)
        data=np.frombuffer(raw,dtype="<f8").reshape(len(group),9,CELLS+27)
        assert np.isfinite(data).all()
        with (root/f"{seed}.npz").open("xb") as f:
            np.savez_compressed(f,records=data)
        print(seed,len(group),flush=True)


if __name__=="__main__" and sys.argv[1:2]==["collect"]:
    collect(Path(sys.argv[2]) if len(sys.argv)>2 else ROOT)


def load(root,seed):
    with np.load(root/f"{seed}.npz") as f:
        return f["records"]


def split(data):
    a=np.repeat(data[:,0],8,axis=0)
    b=data[:,1:].reshape(-1,data.shape[-1])
    return a,b


def features(a,b,mode):
    if mode=="meals":
        x=np.column_stack([a[:,CELLS+18],b[:,CELLS+18]])/80
        return np.hstack((x,x**2,x[:,1:]-x[:,:1],abs(x[:,1:]-x[:,:1]),np.ones((len(a),1))))
    if mode=="motor":
        d=b[:,CELLS:CELLS+18]-a[:,CELLS:CELLS+18]
    elif mode=="after":
        d=b[:,:CELLS]
    elif mode=="activity":
        d=b[:,:CELLS]-a[:,:CELLS]
    else:
        raise ValueError(mode)
    length=np.linalg.norm(d,axis=1,keepdims=True)
    u=d/np.maximum(length,1e-12)
    return np.hstack((u,abs(u),np.log1p(length),np.ones_like(length)))


def swaps(data):
    rng=np.random.default_rng(99101)
    index=np.arange(len(data)*8)
    for i,block in enumerate(data[:,1:,CELLS+18]):
        for n in np.unique(block):
            group=8*i+rng.permutation(np.flatnonzero(block==n))
            index[group]=np.roll(group,1)
    return index


def label(n):
    return np.tile(np.arange(8),n)


def fit(train):
    a,b=split(train)
    causes=np.eye(8)[label(len(train))]
    # A separate policy learns ONLY from regrown trajectories.
    losses=b[:,-8:]
    best=losses<=losses.min(1,keepdims=True)+1e-18
    rewards=best/best.sum(1,keepdims=True)
    weights={}
    for mode in ("activity","after","motor","meals"):
        x=features(a,b,mode)
        targets=np.hstack((causes,rewards)) if mode=="activity" else causes
        weights[mode]=x.T@np.linalg.solve(x@x.T+.05*np.eye(len(x)),targets)
    return weights


def infer(a,b,w):
    logits=features(a,b,"activity")@w["activity"]
    causes={"activity":logits[:,:8].argmax(1)}
    for mode in ("after","motor","meals"):
        causes[mode]=(features(a,b,mode)@w[mode]).argmax(1)
    repairs={k:v^1 for k,v in causes.items()}
    repairs["trial"]=logits[:,8:].argmax(1)
    return causes,repairs


def freeze(root):
    test=load(root,9900)
    a,b=split(test)
    wrong=swaps(test)
    assert np.array_equal(b[wrong,CELLS+18],b[:,CELLS+18])
    plans=[]
    weights={}
    for seed in SEEDS:
        w=fit(load(root,seed))
        weights.update({str(seed)+k:v for k,v in w.items()})
        c,r=infer(a,b,w)
        c["reversed"]=(features(b,a,"activity")@w["activity"][:,:8]).argmax(1)
        c["wrong"]=c["activity"][wrong]
        r["wrong"]=r["activity"][wrong]
        r["trial_wrong"]=r["trial"][wrong]
        plans.append(dict(seed=seed,causes={k:v.tolist() for k,v in c.items()},
                          repairs={k:v.tolist() for k,v in r.items()}))
    with (root/"weights.npz").open("xb") as f:
        np.savez_compressed(f,**weights)
    with (root/"predictions.json").open("x") as f:
        json.dump(plans,f)


def evaluate(root):
    plans=json.loads((root/"predictions.json").read_text())
    picks=[v for plan in plans for v in plan["repairs"].values()]
    picks.append((label(40)^1).tolist())  # Positive control only.
    raw=node("evaluate",parents(9900),picks)
    with (root/"live.json").open("xb") as f:
        f.write(raw)


def outcomes(rows,actions=None):
    ref=[]
    actual=[]
    for row in rows:
        for t in row["trials"]:
            ref.append(row["base"]["food"])
            actual.append((t["original"] if actions is None else
                          t["corrected"][str(actions[len(actual)])])["food"])
    ref,actual=np.array(ref),np.array(actual)
    return (abs(ref-actual).sum(1),actual.sum(1)-ref.sum(1),actual.sum(1))


def report(root):
    data=load(root,9900)
    a,b=split(data)
    plans=json.loads((root/"predictions.json").read_text())
    rows=json.loads((root/"live.json").read_text())
    y=label(len(data))
    sw=swaps(data)
    matched=sw!=np.arange(len(y))
    prior,change,total=outcomes(rows)
    assert not outcomes(rows,y^1)[0].any()
    hurt=change<0
    print("trials, matched, worse, better, same vector",len(y),matched.sum(),hurt.sum(),
          (change>0).sum(),(prior==0).sum())
    print("initial errors all, matched, harmful",prior.sum(),prior[matched].sum(),prior[hurt].sum(),
          "lost meals", -change[hurt].sum())
    for plan in plans:
        print("seed",plan["seed"])
        for k,v in plan["causes"].items():
            z=np.array(v)
            goal=y^1 if k=="reversed" else y
            print(k,"field",(z//2==goal//2).sum(),"exact",(z==goal).sum(),"matched",
                  (z[matched]==goal[matched]).sum(),"by field",(z==goal).reshape(-1,4,2).sum((0,2)))
        for k,v in plan["repairs"].items():
            err,post,meals=outcomes(rows,v)
            print(k,"inverse",(np.array(v)==(y^1)).sum(),"errors",err.sum(),err[matched].sum(),
                  err[hurt].sum(),"restored",((prior>0)&(err==0)).sum(),
                  "broke",((prior==0)&(err>0)).sum(),"regained",(meals[hurt]-total[hurt]).sum())


if __name__=="__main__" and sys.argv[1:2]!=["collect"]:
    {"freeze":freeze,"evaluate":evaluate,"report":report}[sys.argv[1]](
        Path(sys.argv[2]) if len(sys.argv)>2 else ROOT)

