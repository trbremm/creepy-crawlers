"""Direct transfer from surviving pixel rows. No separate registration stripe."""
from pathlib import Path
import json
import sys
from .escher_wings import ROOT, SEEDS, stretch, worker, save
from .escher_branches import attach


def questions():
    specimens=json.loads((ROOT/"escher/wings/specimens.json").read_text())
    for name,picture in specimens.items():
        rows=[[int(v=="#") for v in row] for row in picture]
        assert all(len(r)==17 for r in rows)
        for scale in (1,2):
            for sign in (1,-1):
                target=[stretch(r[::sign],scale) for r in rows]
                for i in range(len(rows)):
                    # The target surviving row is the only evidence of order.
                    # Masked rows never leave the evaluation side.
                    frame=dict(rows=rows,badge=rows[i],witness=target[i],span=16*scale)
                    yield name,sign,i,frame,target


def assess(out,seed):
    tests=list(questions())
    frames=[f for _,_,_,f,_ in tests]
    paired=[]
    for _,_,i,f,target in tests:
        j=len(target)-1-i
        if j==i:
            j=0
        paired.append(dict(f,extra=[[f["rows"][j],target[j]]]))
    replies=worker(attach(out,seed),[dict(frames=batch,cut=dict(bridge=True))
                                     for batch in (frames,paired)])
    report=[]
    for (name,sign,i,f,target),one,two in zip(tests,*replies,strict=True):
        report.append(dict(name=name,sign=sign,row=i,span=f["span"],
                    symmetric=f["badge"]==f["badge"][::-1],
                    one=one["plan"]["choice"],two=two["plan"]["choice"],
                    exact=one["ink"]==target, combined=two["ink"]==target))
    save(out/f"{seed}-feathers.json",report)
    print(seed,len(report),sum(r["symmetric"] for r in report),
          sum(r["exact"] for r in report),sum(r["combined"] for r in report),
          sum(r["one"]==0 for r in report),flush=True)


if __name__=="__main__":
    for seed in SEEDS:
        assess(Path(sys.argv[1]),seed)
