"""Five digital crawler schools. Work from the repository root."""
from pathlib import Path
import itertools as it
import json
import subprocess
import sys
import numpy as np
import scribe

HOME = Path(__file__).resolve().parent
BITS = list(it.product(range(2),repeat=4))
FIELDS = ["bud.stride","copy.distance","dock.reach","fire.gain"]
PHRASES = [
    [("Take short budding steps","Take long budding steps"),
     ("Copy nearby","Copy far away"),("Dock over short distances","Dock over long distances"),
     ("Use low firing gain","Use high firing gain")],
    [("Grow with short steps","Grow with long steps"),
     ("Place copies nearby","Place copies far away"),("Use short docking reach","Use long docking reach"),
     ("Keep firing gain low","Keep firing gain high")]]
ACTIONS = ["Go toward the {}", "Move left of the {}", "Go away from the {}", "Move right of the {}"]


def save(root,name,data):
    with (root/name).open("x") as f:
        json.dump(data,f,indent=1)


def development(style,bits):
    parts=[pair[b] for pair,b in zip(PHRASES[style],bits)]
    for i in range(4):
        ctx=parts[:i]+parts[i+1:]
        yield scribe.prompt(ctx+[parts[i]]),scribe.prompt(ctx+["Wait"])


def behavior(parts):
    for i in (0,1):
        yield scribe.prompt([parts[1-i],parts[i]]),scribe.prompt([parts[1-i],"Wait"])


def requests():
    for style,b in it.product(range(2),BITS):
        yield from development(style,b)
    for f,h in it.product(range(4),repeat=2):
        yield from behavior([ACTIONS[f].format("food"),ACTIONS[h].format("hunter")])
    yield from behavior(["Approach the food","Avoid the hunter"])


def collect(root):
    prompts=sorted(set(it.chain.from_iterable(requests())))
    states,device=scribe.encode(prompts)
    with (root/"smol.npz").open("xb") as f:
        np.savez_compressed(f,prompts=prompts,states=states,device=device)
    print(len(prompts),device)


def language(root):
    with np.load(root/"smol.npz") as a:
        bank=dict(zip(a["prompts"],a["states"].astype(float)))
    def diff(pair):
        x=bank[pair[0]]-bank[pair[1]]
        return x/np.linalg.norm(x)
    w=np.load(scribe.ROOT/"weights.npz")["matched1"]
    def read(parts):
        y=np.array([diff(p) for p in behavior(parts)])@w
        return np.stack((y[:,:2].argmax(1),y[:,2:].argmax(1)),axis=1).tolist()
    tests=[]
    for f,h in it.product(range(4),repeat=2):
        parts=[ACTIONS[f].format("food"),ACTIONS[h].format("hunter")]
        tests.append(dict(parts=parts,target=[[0,f],[1,h]],actual=read(parts)))
    ports=read(["Approach the food","Avoid the hunter"])
    print("behaviour",sum(t["target"]==t["actual"] for t in tests),"/16",ports)
    x=np.array([[diff(p) for p in development(style,b)]
                for style,b in it.product(range(2),BITS)])
    y=np.array(BITS*2)
    train=(np.arange(32)<16)&(y.sum(1)%2==0)
    weights=[]
    for j in range(4):
        z=x[train,j]
        weights.append(z.T@np.linalg.solve(z@z.T+.001*np.eye(len(z)),2*y[train,j]-1))
    written=(np.einsum("ijk,jk->ij",x,weights)>0).astype(int)
    for m in ((np.arange(32)<16)&~train,np.arange(32)>=16):
        print("development",len(y[m]),"exact",np.all(written[m]==y[m],1).sum(),
              "correct by field",(written[m]==y[m]).sum(0))
    return dict(ports=ports,tests=tests,fields=FIELDS,targets=y.tolist(),
                written=written.tolist()),np.array(weights)


if __name__=="__main__" and sys.argv[1:2]==["collect"]:
    collect(Path(sys.argv[2]))


def simulate(ports,xs,phase):
    batch=json.dumps(dict(ports=ports,xs=np.asarray(xs).tolist(),phase=phase))
    out=subprocess.check_output(["node",str(HOME/"apprentice.cjs")],input=batch,text=True)
    return json.loads(out)


def targets(rows):
    return np.array([[r["links"],r["food"]] for r in rows])


def kernel(a,b):
    return np.exp(-((a[:,None]-b)**2).sum(2)/(2*.32**2))


def plan(root):
    lang,w=language(root)
    ports=lang["ports"]
    # Physical coordinates are in the compiler. These are unit interval controls.
    start=.2+.6*np.array(lang["written"][16:])
    edits=(start[:,None,:]+.16*np.vstack((np.eye(4),-np.eye(4)))).reshape(-1,4)
    rng=np.random.default_rng(9801)
    school=rng.random((256,4))
    pool=rng.random((512,4))
    assert not set(map(tuple,school)) & set(map(tuple,np.vstack([start,edits,pool])))
    print("distinct starts",len(np.unique(start,axis=0)))
    lessons=simulate(ports,school,"school")
    observed=simulate(ports,start,"school")
    weights=dict(language=w)
    designs={}
    def add(x):
        key=tuple(x)
        return designs.setdefault(key,len(designs))
    initial=[add(x) for x in start]
    founder=simulate(ports,[None],"freeze")[0]
    # Store every instruction and freeze all choices before evaluating fresh scenes.
    plans=[]
    children=[dict(id="founder",g=founder)]
    for seed in [11,29,47]:
        idx=np.random.default_rng(seed).choice(len(school),192,replace=False)
        x=school[idx]
        y=targets(lessons)[idx]
        mu=y.mean(0)
        inv=np.linalg.inv(kernel(x,x)+.04*np.eye(len(x)))
        coef=inv@(y-mu)
        weights.update({f"x{seed}":x,f"coef{seed}":coef,f"mu{seed}":mu})
        def predict(z):
            return mu+kernel(z,x)@coef
        prior=predict(start)
        residual=targets(observed)-prior
        forecast=predict(edits).reshape(len(start),8,2)
        # Exact kernel ridge rank-one update for one extra measured design.
        cross=kernel(start,x)
        v=cross@inv
        var=1.04-(v*cross).sum(1)
        cov=kernel(start,edits)-v@kernel(x,edits)
        gain=np.stack([row[i*8:i*8+8] for i,row in enumerate(cov)])/var[:,None]
        choices={}
        for name,err in (("blind",np.zeros_like(residual)),("shuffled",np.roll(residual,1,axis=0)),
                         ("matched",residual)):
            updated=forecast+gain[:,:,None]*err[:,None,:]
            picks=[abs(updated[:,:,0]-223).argmin(1),updated[:,:,1].argmax(1)]
            choices[name]=[[add(edits[8*i+j]) for i,j in enumerate(js)] for js in picks]
        scores=predict(pool)
        top=int(scores[:,1].argmax())
        plans.append(dict(seed=seed,idx=idx.tolist(),mean=mu.tolist(),prior=prior.tolist(),
                          choices=choices,top=top,predicted=scores[top].tolist(),winner=add(pool[top])))
        print("frozen",seed,top,scores[top])
    for p,g in zip(plans,simulate(ports,[pool[p["top"]] for p in plans],"freeze")):
        children.append(dict(id=str(p["seed"]),g=g))
    save(root,"children.json",children)
    save(root,"plan.json",dict(language=lang,school=school.tolist(),lessons=lessons,
         observations=observed,initial=initial,plans=plans,control=add(pool[0]),
         designs=list(designs),pool=pool.tolist()))
    with (root/"weights.npz").open("xb") as f:
        np.savez_compressed(f,**weights)


def evaluate(root):
    p=json.loads((root/"plan.json").read_text())
    rows=simulate(p["language"]["ports"],p["designs"],"test")
    save(root,"test.json",rows)


def report(root):
    p=json.loads((root/"plan.json").read_text())
    rows=json.loads((root/"test.json").read_text())
    y=targets(rows)
    base=y[p["initial"]]
    print("starts",len(set(p["initial"])), "link MAE, food",abs(base[:,0]-223).mean(),base[:,1].mean())
    print("unselected",rows[p["control"]])
    for fit in p["plans"]:
        print("seed",fit["seed"],"winner",rows[fit["winner"]])
        print("forecast MAE",abs(base-fit["prior"]).mean(0),"constant",abs(base-fit["mean"]).mean(0))
        for mode,(l,f) in fit["choices"].items():
            print(mode,"link error",abs(y[l,0]-223).mean(),"food",y[f,1].mean())
        for j in (0,1):
            def metric(ids):
                return -abs(y[ids,0]-223) if j==0 else y[ids,1]
            m=metric(fit["choices"]["matched"][j])
            for name,ids in [("start",p["initial"])]+[(k,fit["choices"][k][j]) for k in ("blind","shuffled")]:
                delta=m-metric(ids)
                print(("links","food")[j],name,"wins/losses",sum(delta>0),sum(delta<0))
    assert language(root)[0]==p["language"]


if __name__=="__main__" and sys.argv[1:2]!=["collect"]:
    {"plan":plan,"test":evaluate,"report":report}[sys.argv[1]](
        Path(sys.argv[2]) if len(sys.argv)>2 else HOME/"apprentice1")
