"""Audit the fixed school, show an ambiguous pair and stress the edit size."""
import json
import sys
import tempfile
from pathlib import Path
import numpy as np
import diagnose as d

ROOT=d.ROOT


def transfer():
    group=d.parents(9902)
    raw=d.node("probe",group,step=.12)
    data=np.frombuffer(raw,dtype="<f8").reshape(40,9,d.CELLS+27)
    a,b=d.split(data)
    weights=np.load(ROOT/"weights.npz")
    plans=[]
    swap=d.swaps(data)
    for seed in d.SEEDS:
        w={k:weights[str(seed)+k] for k in ("activity","after","motor","meals")}
        c,r=d.infer(a,b,w)
        c["wrong"]=c["activity"][swap]
        r["wrong"]=r["activity"][swap]
        plans.append(dict(seed=seed,causes={k:v.tolist() for k,v in c.items()},
                          repairs={k:v.tolist() for k,v in r.items()}))
    picks=[v for plan in plans for v in plan["repairs"].values()]
    live=json.loads(d.node("evaluate",group,picks,step=.12,liveSeed=99199))
    key=d.label(40)
    matched=swap!=np.arange(len(swap))
    initial,change,tot=d.outcomes(live)
    print("matched, initial errors, matched error",matched.sum(),initial.sum(),initial[matched].sum())
    x=np.random.default_rng(9902).uniform(.18,.82,(40,4)).repeat(8,axis=0)
    unit=np.repeat(np.eye(4),2,axis=0)*np.tile([-1,1],4)[:,None]
    for p in plans:
        for name in ("activity","after","motor","meals","wrong"):
            z=p["causes"][name]
            action=p["repairs"][name]
            proposed=x+.12*unit[key]+.16*unit[action]
            clip=((proposed<0)|(proposed>1)).any(1)
            err,post,_=d.outcomes(live,action)
            print(p["seed"],name,"correct",sum(key==z),"all/matched error",err.sum(),
                  err[matched].sum(),"clipped",clip.sum(),"restored",sum((initial>0)&(err==0)),
                  "disturbed",sum((initial==0)&(err>0)))
    result=dict(plans=plans,live=live)
    f=ROOT/"transfer.json"
    if f.exists():
        assert json.loads(f.read_text())==result
    else:
        with f.open("x") as out:
            json.dump(result,out)


def witness():
    data=d.load(ROOT,9900)
    a,b=d.split(data)
    plans=json.loads((ROOT/"predictions.json").read_text())
    rows=json.loads((ROOT/"live.json").read_text())
    err,delta,tot=d.outcomes(rows)
    j,k=301,302
    assert np.array_equal(b[j,d.CELLS:d.CELLS+19],b[k,d.CELLS:d.CELLS+19])
    assert np.array_equal(rows[37]["trials"][5]["original"]["food"],
                          rows[37]["trials"][6]["original"]["food"])
    print("parent 37, original meals",int(a[j,d.CELLS+18]),"fresh",tot[j]-delta[j])
    for i in (j,k):
        print(i,d.FIELDS[(i%8)//2],"+" if i%2 else "-","probe",int(b[i,d.CELLS+18]),
              "fresh",tot[i],"predictions",[p["causes"]["activity"][i] for p in plans])
    h=np.stack([a[j,:d.CELLS],b[j,:d.CELLS],b[k,:d.CELLS]]).reshape(3,4,12,32)
    diff=abs(h[1]-h[2])
    t=np.flatnonzero(diff.max(axis=(0,2))>1e-10)[0]
    cue,cell=np.unravel_index(diff[:,t].argmax(),(4,32))
    print("first difference (zero based) cue,tick,cell",cue,t,cell,"parent,dock+,gain-",h[:,cue,t,cell])
    for p in plans:
        actions=p["repairs"]["activity"]
        e,post,meals=d.outcomes(rows,actions)
        print(p["seed"],"restored meals",meals[[j,k]],"erased benefits",sum((delta>0)&(post<=0)))
        assert p["repairs"]["trial"]==actions


def check():
    weights=np.load(ROOT/"weights.npz")
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        d.collect(root)
        for s in (*d.SEEDS,9900):
            np.testing.assert_array_equal(d.load(root,s),d.load(ROOT,s))
        d.freeze(root)
        d.evaluate(root)
        for k,w in np.load(root/"weights.npz").items():
            np.testing.assert_allclose(w,weights[k],atol=1e-9)
        for f in ("predictions.json","live.json"):
            assert (root/f).read_bytes()==(ROOT/f).read_bytes()
    print("Exact replay of original measurements, choices and live results")


if __name__=="__main__":
    {"transfer":transfer,"witness":witness,"check":check}[sys.argv[1]]()
