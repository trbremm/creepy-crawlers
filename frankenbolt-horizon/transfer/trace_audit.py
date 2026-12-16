"""Independently replay the six measurements allowed to each frozen policy."""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent


def read(name):
    return json.loads((HERE/(name+".json")).read_bytes())


for task,seed in (("motion",24101),("memory",24201)):
    history = read("trace-frozen")[task]["trace"]
    records = read("trace-"+task)
    assert records["seeds"] == list(range(seed,seed+16))
    if task=="memory":
        assert len(records["checks"])==16
        for row in records["checks"]:
            assert row["attempts"]==0 and row["reload"]==250
            assert all(p["restored"]==0 for p in row["probes"])
    table = np.array(records["table"])[:,:,:,:2]*30
    panels = read("trace-panels-"+task)
    results = read("trace-results")[task]["scores"]
    assert len(panels)==4
    chosen = []
    effects = {}
    for seed,world,fold in zip(records["seeds"][:4],table[:4],panels,strict=True):
        assert len(fold["paths"])==(300 if task=="motion" else 24)
        for path in fold["paths"]:
            cells = list(map(tuple,path["prefix"]))
            assert len(set(cells))==5 and cells[0]==(0,0)
            a,b = cells[-1]
            assert (a,0)==min(cells[:4],key=lambda p:(world[p].mean(),p))
            assert b and all(j==0 for i,j in cells[:4])
            signs = list(world[0,0]<world[a,0])+[world[a,b].sum()<world[a,0].sum()]
            key = "".join("1" if v else "0" for v in signs)
            assert key==path["key"]
            action = int(history.get(key,dict(total=0))["total"] < -1e-12)
            assert action==path["actions"]["trace"]
            sixth = tuple(path["sixth"][action])
            assert sixth not in cells and sixth[0]==(0 if action else a)
            child = min(cells+[sixth],key=lambda p:(world[p].mean(),p))
            assert list(child)==path["chosen"][action]
            chosen.append(table[4:,child[0],child[1]])
            a,b = path["chosen"]
            effect = (table[4:,b[0],b[1]]-table[4:,a[0],a[1]]).mean()
            effects.setdefault((seed,tuple(cells)),{})[sixth[1]] = float(effect)
    np.testing.assert_allclose(np.mean(chosen,axis=0),results["trace"]["by_world"],atol=1e-10,rtol=0)
    print(task,len(chosen),"panels reproduced")
    mixed = {k:v for k,v in effects.items() if min(v.values()) < -1e-12 and max(v.values()) > 1e-12}
    print(len(mixed),"of",len(effects),"prefixes with opposite effects",next(iter(mixed.items()),None))
