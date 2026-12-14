"""Read four-way logits without torch. Optional trace path and host world number."""
import json
from pathlib import Path
from statistics import mean
import sys

data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else
                       Path(__file__).with_name("delta_graft.json")).read_text())


def pick(x):
    return [r.index(max(r)) for r in x]


def margin(row,correct):
    return row[correct]-max(v for i,v in enumerate(row) if i!=correct)


print("seconds",data["seconds"],data["colours"])
for depth,fit in data.get("fits",{}).items():
    print(depth,fit)
for label in ("replay","fresh"):
    if label not in data:
        continue
    d = data[label]
    worlds,cases = d["worlds"],d["cases"]
    good = [i for i,(_,p) in enumerate(worlds) if pick(d["base"][i])==p]
    print(d["objects"],"good worlds",good,"edits",len(cases),"order 0",sum(worlds[i][0]==0 for i,j,s in cases))
    if not cases:
        continue
    for depth,geometry in d.get("geometry",{}).items():
        for field,values in geometry.items():
            print(depth,field,"min mean max",*(round(x,4) for x in (min(values),mean(values),max(values))))
    for depth,x in d["lengths"].items():
        print(depth,"mean delta/whole length ratio",round(mean(a/b for a,b in x),3))
    print("name joint target retained pairs | mean new-old shifts target other | mean other margin change, reduced count | mean absolute other shift")
    for name,logits in d["scores"].items():
        wins = set()
        metrics = []
        for (i,j,s),y in zip(cases,logits):
            p,t = worlds[i][1],worlds[j][1]
            x = d["base"][i]
            o = 1-s
            ans = pick(y)
            if ans==t:
                wins.add((i,j))
            shifts = [(y[q][t[s]]-y[q][p[s]])-(x[q][t[s]]-x[q][p[s]]) for q in (s,o)]
            diff = margin(y[o],p[o])-margin(x[o],p[o])
            metrics.append((ans[s]==t[s],ans[o]==p[o],*shifts,diff,diff<-.0002))
            if len(sys.argv)>2 and i==int(sys.argv[2]):
                print(" ",i,j,p,"to",t,"got",ans,"other margin change",round(diff,3))
        a,b,c,e,f,g = zip(*metrics)
        print(name,len(wins),sum(a),sum(b),sum((j,i) in wins for i,j in wins)//2,
              "|",round(mean(c),3),round(mean(e),3),"|",round(mean(f),3),sum(g),
              "|",round(mean(map(abs,e)),3))
    if label=="replay" and "24_negative" in d["scores"]:
        for depth in ("24","29"):
            def wins(mode):
                return {(i,j) for (i,j,s),row in zip(cases,d["scores"][depth+"_"+mode])
                        if pick(row)==worlds[j][1]}
            pos,neg = wins("unit"),wins("negative")
            signed = pos-neg
            print(depth,"won both signs", sorted(pos & neg),"positive only",sorted(signed),
                  "positive-only reversible",sorted((i,j) for i,j in signed if i<j and (j,i) in signed))
            for s in (0,1):
                subset = {(i,j) for i,j,t in cases if t==s}
                print("slot",s,"unit",len(pos & subset),"of",len(subset),
                      "also negative",len(pos & neg & subset))
