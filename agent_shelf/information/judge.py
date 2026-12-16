"""School 7. Learn which response to an unexpected digital edit pays."""
from pathlib import Path
import sys
import json
import subprocess
import numpy as np
import diagnose as d
from apprentice import HOME,simulate

ROOT=HOME/"judgement1"
TRAIN=(10111,10129,10147)
TEST=10199
NAMES=("preserve","repair","develop","investigate")
EDIT=np.array([0.,.05,.05])
COST=.15


def save(path,data):
    with path.open("x") as f:
        json.dump(data,f)


def parents(seed):
    x=np.random.default_rng(seed).uniform(.18,.82,(64,4))
    return simulate(d.PORTS,x,"freeze")


def worlds(seed,diagnoses,phase):
    inp=json.dumps(dict(parents=parents(seed),diagnoses=diagnoses.tolist(),seed=seed,phase=phase))
    return json.loads(subprocess.check_output(["node",str(HOME/"judge.cjs")],input=inp.encode()))


def senses(seed):
    data=np.frombuffer(d.node("probe",parents(seed)),dtype="<f8").reshape(64,9,d.CELLS+27)
    a,b=d.split(data)
    return read_traces(a,b)


def read_traces(a,b):
    with np.load(d.ROOT/"weights.npz") as w:
        scores=d.features(a,b,"activity")@w["11activity"][:,:8]
    def summary(row):
        h=row[:,:d.CELLS].reshape(-1,4,12,32)
        taps=h[:,:,[4,11],0].reshape(len(row),-1)
        return np.column_stack([taps,np.abs(h).mean((1,3))])
    gap=np.sort(scores,axis=1)[:,-1]-np.sort(scores,axis=1)[:,-2]
    strength=np.linalg.norm(a[:,:d.CELLS]-b[:,:d.CELLS],axis=1)
    return scores.argmax(1),np.column_stack([strength,gap,scores,summary(a),summary(b)])


def collect(root):
    root.mkdir(exist_ok=True)
    for seed in (*TRAIN,TEST):
        diagnoses,x=senses(seed)
        rows=worlds(seed,diagnoses,"train" if seed in TRAIN else "observe")
        first=np.array([r["first"] for r in rows])
        pilot=np.array([r["pilot"] for r in rows])
        outcome=np.array([r["outcome"] for r in rows]) if seed in TRAIN else np.empty(0)
        with (root/f"{seed}.npz").open("xb") as f:
            np.savez_compressed(f,diag=diagnoses,x=x,first=first,pilot=pilot,outcome=outcome)
        print(seed,flush=True)


if __name__=="__main__" and sys.argv[1:2]==["collect"]:
    collect(Path(sys.argv[2]) if len(sys.argv)>2 else ROOT)


def load(root,seed):
    with np.load(root/f"{seed}.npz") as f:
        return {k:f[k] for k in f.files}


def inputs(data,meals=False):
    a,b=data["first"].T
    first=np.column_stack([a,b,b-a,abs(b-a)])
    if meals:
        return first
    return np.column_stack([first,data["x"],data["x"][:,30:]-data["x"][:,10:30]])


def take(matrix,idx):
    return matrix[np.arange(len(idx)),idx]


def inspect(pilot,n=3):
    return (pilot[:,:n].mean(2)-EDIT[:n]).argmax(1)


def labels(data):
    raw=data["outcome"].mean(2)
    u=raw[:,1:]-EDIT
    delta=raw[:,1]-raw[:,0]
    # Predict advantages vs keeping the change. Parallel restricted pilot
    # without any extension provides a complete ablation of development.
    return np.column_stack([u[:,1]-u[:,0],u[:,2]-u[:,0],
               take(u,inspect(data["pilot"]))-u[:,0]-COST,
               take(u,inspect(data["pilot"],2))-u[:,0]-COST,delta])


def grow(x,y,ids,rng,depth=0):
    # Multi-output regression trees. Every leaf estimates action values.
    if depth>=8 or len(ids)<16:
        return y[ids].mean(0).tolist()
    cols=rng.choice(x.shape[1],min(16,x.shape[1]),replace=False)
    cols=np.unique(np.r_[cols,0,1,2])
    sample=x[ids][:,cols]
    order=sample.argsort(axis=0)
    vals=np.take_along_axis(sample,order,0)
    sums=y[ids[order]].cumsum(0)
    n=np.arange(1,len(ids))[:,None]
    left=sums[:-1]
    right=sums[-1]-left
    gain=(left**2).sum(2)/n+(right**2).sum(2)/(len(ids)-n)
    gain[(n<6)|(n>len(ids)-6)|(vals[:-1]==vals[1:])]=-np.inf
    i,j=np.unravel_index(gain.argmax(),gain.shape)
    if not np.isfinite(gain[i,j]):
        return y[ids].mean(0).tolist()
    split=float(vals[i,j])
    a=ids[order[:,j]]
    return [int(cols[j]),split,grow(x,y,a[:i+1],rng,depth+1),grow(x,y,a[i+1:],rng,depth+1)]


def predict(forest,x):
    def leaf(t,row):
        while len(t)==4:
            t=t[2 if row[t[0]]<=t[1] else 3]
        return t
    return np.mean([[leaf(t,row) for row in x] for t in forest],0)


def choose(pred):
    scores=np.column_stack([np.zeros(len(pred)),pred[:,:3]])
    direct=scores[:,:3].argmax(1)
    first=scores.argmax(1)
    reduced=np.column_stack([scores[:,:2],pred[:,3]]).argmax(1)
    return dict(first=first,direct=direct,reduced=reduced,advantage=pred[:,4],scores=scores)


def commit(index,pilot,n=3):
    actions=index.copy()
    ask=index==n
    if ask.any():
        actions[ask]=inspect(pilot[ask],n)
    return actions


def freeze(root):
    test=load(root,TEST)
    assert not test["outcome"].size
    plans=[]
    for seed in TRAIN:
        train=load(root,seed)
        y=labels(train)
        rng=np.random.default_rng(seed)
        trees={}
        plan=dict(seed=seed,fixed=int(np.r_[0,y[:,:3].mean(0)].argmax()))
        for mode in ("full","meals"):
            x=inputs(train,mode=="meals")
            forest=[grow(x,y,rng.integers(len(x),size=len(x)),rng) for _ in range(64)]
            trees[mode]=forest
            pred=predict(forest,inputs(test,mode=="meals"))
            c=choose(pred)
            c["action"]=commit(c["first"],test["pilot"])
            c["restricted"]=commit(c["reduced"],test["pilot"],2)
            plan[mode]={k:v.tolist() for k,v in c.items()}
        save(root/f"reader{seed}.json",trees)
        plans.append(plan)
    save(root/"choices.json",plans)


def evaluate(root):
    assert (root/"choices.json").exists()
    save(root/"fresh.json",worlds(TEST,load(root,TEST)["diag"],"test"))


def evidence(root):
    data=load(root,TEST)
    raw=np.array(json.loads((root/"fresh.json").read_text())).mean(2)
    plans=json.loads((root/"choices.json").read_text())
    return data,raw,plans


def report(root):
    data,raw,plans=evidence(root)
    u=raw[:,1:]-EDIT
    delta=raw[:,1]-raw[:,0]
    plus,minus,flat=delta>0,delta<0,delta==0
    pilot=inspect(data["pilot"])
    query=take(u,pilot)-COST
    constant=np.r_[u.mean(0),query.mean()]
    print("injury/gain/flat",minus.sum(),plus.sum(),flat.sum(),"parent",raw[:,0].mean(),
          "fixed P R D I",constant,"oracle",u.max(1).mean())
    correct=data["diag"]==d.label(64)
    tie=data["first"][:,0]==data["first"][:,1]
    for p in plans:
        f,m=({k:np.array(v) for k,v in p[key].items()} for key in ("full","meals"))
        first,act=f["first"],f["action"]
        ask=first==3
        value=take(u,act)-COST*ask
        direct=take(u,f["direct"])
        reduced=take(u,f["restricted"])-COST*(f["reduced"]==2)
        random=direct+ask.mean()*(query-direct)
        simple=take(u,m["action"])-COST*(m["first"]==3)
        print("seed",p["seed"],"first",np.bincount(first,minlength=4),
              "final",np.bincount(act,minlength=3),"fixed",NAMES[p["fixed"]])
        print("net",value.mean(),"direct",direct.mean(),"random",random.mean(),
              "no develop",reduced.mean(),"meals",simple.mean())
        for name,other in (("preserve",u[:,0]),("direct",direct),("random",random),("no develop",reduced)):
            gap=(value-other).reshape(-1,8).mean(1)
            print(name,"parents + -",sum(gap>1e-10),sum(gap< -1e-10))
        result=take(raw[:,1:],act)
        print("sign correct harmful/useful",sum(minus&(f["advantage"]<0)),sum(plus&(f["advantage"]>0)))
        print("gains surviving",sum(plus&(result>raw[:,0])),"auto",sum(plus&(raw[:,2]>raw[:,0])),
              "injuries helped",sum(minus&(result>raw[:,1])),"flat hurt",sum(flat&(result<raw[:,1])))
        for name,mask in (("injury",minus),("gain",plus),("tie",flat)):
            print(name,"actions",np.bincount(act[mask],minlength=3))
        print("develop better than keep",sum((act==2)&(u[:,2]>u[:,0])),
              "develop beats repair too",sum((act==2)&(u[:,2]>u[:,:2].max(1))))
        for name,mask in (("all",ask),("correct",ask&correct),("wrong",ask&~correct),("equal meals",ask&tie)):
            print(name,"queries",sum(mask),"net delta total",(query-direct)[mask].sum())


if __name__=="__main__" and sys.argv[1:2]!=["collect"]:
    {"freeze":freeze,"evaluate":evaluate,"report":report}[sys.argv[1]](
        Path(sys.argv[2]) if len(sys.argv)>2 else ROOT)

