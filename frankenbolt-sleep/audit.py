"""Independent heat, force, retention, structural and matched-probe accounting."""
from pathlib import Path
import gzip
import json
from statistics import mean
import numpy as np

here = Path(__file__).parent
root = here/"result"
def read(name):
    return json.loads(gzip.decompress((root/(name+".json.gz")).read_bytes()))

train,forks = read("training"),read("forks")
assert len(train)==128 and len(forks)==160
adults = {r["seed"]:r for r in train if r["mode"]=="adaptive"}
assert len(adults)==32


def check(events,mode,seed,start=0,prev=None):
    heat = prev["heat"] if prev else 0.
    load = np.array(prev["load"]) if prev else np.zeros(2)
    site = (prev["site"]+2*prev["side"]-1)%8 if prev else 0
    rng = np.random.default_rng(seed+30000)
    stable = rng.integers(2,size=(3,8))
    weather = rng.uniform(-np.pi,np.pi,224)
    terrain = []
    for z in range(2):
        rng = np.random.default_rng(seed+1000*z)
        rng.uniform(-.12,.12,(8,2))
        terrain.append(rng.uniform(-np.pi,np.pi,(8,2)))
    for i,e in enumerate(events,start):
        assert e["site"]==site
        heat = .9*heat+(0. if mode=="free" else .01*e["upkeep"])
        assert abs(heat-e["heat"])<1e-10
        load *= .97
        if "side" in e:
            side = int(e["request"]>0)
            z = int(i>=80)
            assert side==e["side"] and e["fixed"]==(side==stable[z,site])
            a = terrain[z][site,side] if e["fixed"] else weather[i]
            load += .42*np.array([np.cos(a),np.sin(a)])
            site = (site+2*side-1)%8
        assert np.allclose(load,e["load"],atol=1e-12,rtol=0)
        assert abs(max(0.,np.linalg.norm(load)-2.4/(1+heat))-e["strain"])<1e-10


def avg(xs):
    return round(mean(xs),7)


def probe_scores(rows):
    records = [e for r in rows for e in r["probe"]["records"]]
    return [avg(e["error"] for e in records if e["zone"]==z) for z in range(3)]


out = dict(training={},sleep={})
for mode in ("free","keep","uniform","adaptive"):
    group = [r for r in train if r["mode"]==mode]
    assert len(group)==32
    for r in group:
        check(r["events"],mode,r["seed"])
    events = [e for r in group for e in r["events"]]
    out["training"][mode] = dict(strain=avg(e["strain"] for e in events),
        heat=avg(e["heat"] for e in events),upkeep=avg(e["upkeep"] for e in events),
        errors=probe_scores(group))
for arm in ("wake","rest","replay","prune","both"):
    group = [r for r in forks if r["arm"]==arm]
    assert len(group)==32
    removed = []
    for r in group:
        adult = adults[r["seed"]]
        assert r["before"]==adult["probe"]
        assert len(r["interval"])==len(r["after"])==32
        check(r["interval"]+r["after"],"adaptive",r["seed"],160,adult["events"][-1])
        if arm!="wake":
            assert not any("side" in e for e in r["interval"])
            n = r["before"]["contacts"]
            assert r["probe"]["contacts"]==n-(n//4 if arm in ("prune","both") else 0)
        for a,b in zip(r["before"]["records"],r["probe"]["records"],strict=True):
            if a["present"] and not b["present"]:
                removed.append(a)
    out["sleep"][arm] = dict(errors=probe_scores(group),
        contacts=avg(r["probe"]["contacts"] for r in group),expense=avg(r["probe"]["expense"] for r in group),
        calibration=avg(r["probe"]["calibration"] for r in group),
        lost_matches=len(removed),lost_fixed_matches=sum(e["fixed"] for e in removed),
        after=avg(e["strain"] for r in group for e in r["after"]),
        end_heat=avg(r["interval"][-1]["heat"] for r in group))
for phase in out:
    for arm,record in out[phase].items():
        print(arm,record)
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")
