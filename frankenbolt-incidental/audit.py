"""Independent accounting from actual paths. No volume or evaluator imports."""
from pathlib import Path
import gzip
import json
from statistics import mean
import numpy as np

here = Path(__file__).parent
rows = json.loads(gzip.decompress((here/"result/lives.json.gz").read_bytes()))
results = json.loads((here/"result/results.json").read_bytes())
data = {(r["seed"],r["arm"]):r["events"] for r in rows}
assert len(data)==len(rows)==160

def cost(load):
    return max(0.,float(np.linalg.norm(load))-2.4)

out = {}
for seed in range(4101,4133):
    rng = np.random.default_rng(seed)
    rng.uniform(-.12,.12,(8,2))
    angle = rng.uniform(-np.pi,np.pi,(8,2))
    pushes = .42*np.stack((np.cos(angle),np.sin(angle)),axis=-1)
    first,whole,late,choices = {},{},{},{}
    for arm in results["scores"]:
        events = data[seed,arm]
        assert len(events)==160
        site,load = 0,np.zeros(2)
        for e in events:
            assert site==e["site"] and np.array_equal(load,e["load"])
            motion = 1 if e["request"]>0 else -1
            assert motion==e["motion"]
            push = pushes[site,int(motion>0)]
            assert np.array_equal(push,e["push"])
            load = .97*load+push
            assert np.array_equal(load,e["after"])
            site = (site+motion)%8
        i = next((t for t,e in enumerate(events) if cost(e["load"])>0),None)
        assert i==results["first_index"][str(seed)]
        whole[arm] = mean(cost(e["after"]) for e in events)
        if i is not None:
            e = events[i]
            first[arm] = cost(e["after"])
            choices[arm] = e["motion"]
            late[arm] = mean(cost(k["after"]) for k in events[i+1:]) if i+1<len(events) else None
    out[seed] = dict(tick=i,first=first,choices=choices,life=whole,later=late)
    if i is not None:
        e = data[seed,"all"][i]
        old = data[seed,"all"][:i-1]
        out[seed].update(site=e["site"],prior=[j for j,x in enumerate(old) if x["site"]==e["site"]],
                         options=[cost(.97*np.array(e["load"])+p) for p in pushes[e["site"]]])
        if choices["all"]!=choices["strain_only"]:
            print(seed,i,"old",out[seed]["prior"],"first and life differences",
                  round(first["all"]-first["strain_only"],4),round(whole["all"]-whole["strain_only"],4))

valid = [v for v in out.values() if v["first"]]
print("Reached strain",len(valid))
for arm in results["scores"]:
    assert abs(mean(v["life"][arm] for v in out.values())-results["scores"][arm]["lifetime_mean"])<1e-10
    assert abs(mean(v["first"][arm] for v in valid)-results["scores"][arm]["first_mean"])<1e-10
    for stage in ("first","life"):
        d = [v[stage]["all"]-v[stage][arm] for v in out.values() if v[stage]]
        print(arm,stage,"lower / same / higher",sum(x<0 for x in d),d.count(0),sum(x>0 for x in d))
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")
