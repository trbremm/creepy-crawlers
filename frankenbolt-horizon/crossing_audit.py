"""Which cross peaks require both sources under this representation?"""
from pathlib import Path
import json
home=Path(__file__).resolve().parent
def read(name):
    return json.loads((home/(name+".json")).read_bytes())


def audit():
    report={}
    for task,w in [("motion",7),("memory",4)]:
        graphs=read("neighbours/"+task+"-graphs")
        report[task]={}
        for mode,rows in read("crossing/"+task+"-trials").items():
            joint=[]
            for row in rows:
                if not row["active"]:
                    continue
                i=row["line"] if w==7 else 3*row["line"]+row["fold"]
                g=graphs[i]["graph"]
                p=row["arms"]["cross"]["p"]
                x,y=divmod(p,w)
                def touches(k):
                    cells=[divmod(j,w) for j,on in enumerate(g["edges"][k]) if on]
                    assert (x,y) not in cells
                    return any(a==x for a,b in cells),any(b==y for a,b in cells)
                a,b=touches(row["a"]),touches(row["b"])
                assert (a[0] and b[1]) or (b[0] and a[1])
                if mode=="unseen":
                    assert g["count"][p][p]==0 and p not in row["prefix"]
                if not all(a) and not all(b):
                    joint.append(row)
            picked=[r for r in joint if r["arms"]["cross"]["chosen"]]
            wins=[r for r in picked if r["arms"]["cross"]["loss"] < r["arms"]["eligible"]["loss"]-1e-10]
            losses=[r for r in picked if r["arms"]["cross"]["loss"] > r["arms"]["eligible"]["loss"]+1e-10]
            report[task][mode]=dict(joint=len(joint),selected=len(picked),wins=len(wins),losses=len(losses))
            if wins:
                r=wins[0]
                print(task,mode,r["line"],r["fold"],r["draw"],[divmod(r[k],w) for k in ("a","b")],divmod(r["arms"]["cross"]["p"],w),r["arms"]["cross"]["loss"],r["arms"]["eligible"]["loss"])
    return report


if __name__=="__main__":
    print(audit())
