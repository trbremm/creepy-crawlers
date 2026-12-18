"""Audit the recorded data and run fresh local interventions without a teacher."""
from pathlib import Path
import json
import random
import sys
from .escher_wings import SEEDS, stretch, save, worker
from .escher_branches import attach


def read(out, key):
    return json.loads((out/(key+".json")).read_text())


def reference(f):
    """Independent dyadic solver with the same tie convention."""
    n=len(f["badge"])-1
    step=f["span"]//n
    cue=f["witness"][::step]
    def solve(x,a,b):
        if a==b or a[::-1]==b:
            if a==a[::-1]:
                return [0]*len(a)
            return x if a==b else x[::-1]
        m=len(a)//2
        if m==1:
            return [0]*len(a)
        return solve(x[:m+1],a[:m+1],b[:m+1])+solve(x[m:],a[m:],b[m:])[1:]
    return [stretch(solve(row,f["badge"],cue),step) for row in f["rows"]]


def challenge():
    for seed,count,width,scale in ((101,2,8,2),(103,4,16,2),(107,8,8,1),(109,8,16,2)):
        rng=random.Random(seed)
        def pattern():
            return [0]+[rng.randrange(2) for _ in range(width-1)]+[0]
        marks=[pattern() for _ in range(count)]
        rows=[[pattern() for _ in range(count)] for _ in range(4)]
        signs=[rng.choice([-1,1]) for _ in range(count)]
        changed=rng.randrange(count)
        def line(parts,order):
            return sum((p[::s][:-1] for p,s in zip(parts,order)),[])+[0]
        for flip in (False,True):
            order=signs.copy()
            if flip:
                order[changed]*=-1
            base=[1]*count
            yield dict(seed=seed,changed=changed,width=width,order=order,
                       frame=dict(badge=line(marks,base),witness=stretch(line(marks,order),scale),
                                  rows=[line(row,base) for row in rows],span=count*width*scale),
                       target=[stretch(line(row,order),scale) for row in rows])


def audit(out,seed):
    base=read(out,"cases")
    mixed=read(out,"mixed")
    before=read(out,f"{seed}-trace")
    joined=read(out,f"{seed}-branches")
    for group in (base,mixed):
        for a,b in zip(group[::2],group[1::2]):
            assert a["target"]!=b["target"]
            for key in ("badge","span","rows"):
                assert a["frame"][key]==b["frame"][key]
        assert all(reference(r["frame"])==r["target"] for r in group)
    for i,r in enumerate(base):
        assert joined[0][i]["ink"]==r["target"]
        assert joined[0][i]["plan"]==before["live"][i]["plan"]
        if seed==11 and r["factor"]>1:
            assert before["live"][i]["ink"]!=r["target"]
        if r["style"]=="wing":
            assert [j for j,v in enumerate(joined[0][i]["ink"][-1]) if v]==[r["frame"]["span"]//2]
        for name in ("no_axis","no_mark","hidden"):
            assert not any(map(any,before[name][i]["ink"]))
    assert all(v["ink"]==r["target"] for v,r in zip(joined[4],mixed,strict=True))
    assert all(not any(map(any,v["ink"])) for v in joined[5])


def fresh(out,seed,tests):
    frames=[r["frame"] for r in tests]
    ambiguous=dict(badge=[0,1,0,1,0],witness=[0,1,0,1,0],span=4,rows=[[0,1,0,0,0]])
    spec=attach(out,seed)
    jobs=[dict(frames=frames,cut=dict(tree=4,bridge=True)),
          dict(frames=[ambiguous],cut=dict(tree=4,bridge=True))]
    live,blank=worker(spec,jobs)
    assert blank[0]["plan"]["choice"]==0 and blank[0]["ink"]==[[0]*5]
    score=sum(r["ink"]==t["target"] for r,t in zip(live,tests,strict=True))
    simple=sum(reference(r["frame"])==r["target"] for r in tests)
    locality=[]
    for i in range(0,len(tests),2):
        t=tests[i]
        stride=t["frame"]["span"]//len(t["order"])
        lo=t["changed"]*stride
        changes={x for a,b in zip(live[i]["ink"],live[i+1]["ink"])
                 for x,(u,v) in enumerate(zip(a,b)) if u!=v}
        locality.append(bool(changes) and min(changes)>lo and max(changes)<lo+stride)
    print(seed,score,simple,locality,flush=True)
    return dict(correct=score,rule=simple,locality=locality,live=live,ambiguous=blank)


if __name__=="__main__":
    out=Path(sys.argv[1])
    tests=save(out/"challenge.json",list(challenge()))
    for seed in SEEDS:
        audit(out,seed)
        save(out/f"{seed}-confirmation.json",fresh(out,seed,tests))
