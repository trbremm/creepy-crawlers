"""Check the archived bloodlines without rerunning the twins."""
import json
from pathlib import Path
from statistics import mean
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from mendel.designer import validate

def read(name):
    return json.loads((ROOT/"frankenbolt-horizon/designers"/(name+".json")).read_bytes())


lines=read("lineage")
frozen=read("frozen")
for i,line in enumerate(lines):
    assert line["selected"][0]["population"]==line["shuffled"][0]["population"]
    for arm,records in line.items():
        for t,r in enumerate(records):
            assert len(r["population"])==16
            assert sorted(r["assigned"])==list(range(16))
            assert r["rank"]==sorted(range(16),key=lambda j:r["trials"][r["assigned"][j]]["loss"])
            for j,(g,trial) in enumerate(zip(r["population"],r["trials"],strict=True)):
                validate(g)
                assert len(set(map(tuple,trial["tried"])))==6 and trial["child"] in trial["tried"]
                if not t:
                    continue
                prev=records[t-1]
                parents=r["parents"][j]
                if j<2:
                    assert prev["rank"][j]==parents[0] and g==prev["population"][parents[0]]
                else:
                    a,b,k=parents
                    assert a!=b and a in prev["rank"][:6] and b in prev["rank"][:6]
                    assert all(p==k or g[p] in (prev["population"][a][p],prev["population"][b][p]) for p in g)
        assert frozen[arm][i]==records[-1]["population"][records[-1]["rank"][0]]
for k in frozen["selected"][0]:
    print(k,*[round(mean(g[k] for line in lines for g in line[a][t]["population"]),3)
              for a,t in (("selected",0),("selected",7),("shuffled",7))])
for task,results in read("results").items():
    print(task)
    for k,v in results.items():
        print(k,round(v["loss"]*.03,6),v["selected_wins"])

# Post-test diagnostic only. No designer can see these oracle losses.
import numpy as np
for task,exam in (("motion","physical"),("memory","changed")):
    data=np.array(read("exams")[exam])
    for name in ("selected","random"):
        samples=[]
        for line in read(task)[name]:
            for i,fold in enumerate(line):
                score=np.delete(data,i,0)[:,:,:,:2].mean(axis=(0,3))*.03
                best=min(score[tuple(c)] for c in fold["tried"])
                chosen=score[tuple(fold["child"])]
                assert abs(chosen-fold["loss"]*.03)<1e-12
                samples.append([best,chosen-best])
        print(task,name,"best sampled and selection gap",np.mean(samples,axis=0))
