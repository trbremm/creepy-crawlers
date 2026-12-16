"""Independent accounting and finite perturbations. No live volume imports."""
from pathlib import Path
import gzip
import json
import numpy as np

here = Path(__file__).parent
root = here/"result"
def read(path):
    return json.loads(gzip.decompress((path/"lives.json.gz").read_bytes()))

old = {(r["course"]["arm"],r["course"]["seed"]):r["training"]
       for r in read(here.parent/"frankenbolt-stress-flow/result")}
rows = read(root)
scores = json.loads((root/"results.json").read_bytes())
xyz = np.array(json.loads((root/"board.json").read_bytes())["volume"]["geometry"]["xyz"])
axis = xyz[:,:2]/np.linalg.norm(xyz[:,:2],axis=1,keepdims=True)
links = np.exp(-np.sum((xyz[:,None]-xyz[None,:])**2,axis=-1)/.32)
links /= links.sum(axis=1,keepdims=True)
theta = np.arctan2(axis[:,1],axis[:,0])
basis = np.column_stack((np.cos(2*theta),np.sin(2*theta)))
basis -= basis.mean(axis=0)
project = basis @ np.linalg.pinv(basis)

def flow(x,gain):
    for _ in range(6):
        x = np.tanh(gain*(x @ links.T))
    return x

def pulse(events):
    return ((np.array([e["start"] for e in events]) @ axis.T)**2
            -(np.array([e["rested"] for e in events]) @ axis.T)**2)

def slope(x,gain):
    return (flow(x+1e-6,gain)-flow(x-1e-6,gain))/2e-6

def ratio(x,gain):
    return np.sqrt(np.mean(slope(x,gain)**2,axis=1))

def avg(v):
    return round(float(np.mean(v)),6)

out = {}
assert len(rows)==24
for arm in scores:
    twins = [r for r in rows if r["course"]["arm"]==arm]
    assert len(twins)==4
    costs,diffs,initial,final,live,means,patterns,shifts,rates = [],[],[],[],[],[],[],[],[]
    ceilings = []
    for r in twins:
        c = r["course"]
        events = r["training"]
        seed = c["seed"]
        reference = old["ordinary",seed]
        for i,(e,o) in enumerate(zip(events,reference,strict=True)):
            for key in ("booth","kind","signal","full","start"):
                assert e[key]==o[key]
            if arm in ("ordinary","unit"):
                assert all(e[k]==v for k,v in old[arm,seed][i].items() if k!="fields")
            assert e["inspect"]==int(e["request"]>0)
            assert e["cue"]==e["inspect"]*e["signal"]
            go = int(bool(e["delivered"]))
            assert go==1-e["stop_request"]
            need = np.array(e["start"])+.025*e["inspect"]+.08*go
            need[c["target"]] -= .52*go*e["full"]
            assert np.allclose(need,e["rested"],rtol=0,atol=1e-12)
            costs.append(float(need@need))
        x = pulse(events)
        assert np.max(np.abs(x-x.mean(1,keepdims=True)-x@project))<1e-12
        def field(name):
            return np.array([e["fields"][name] for e in events])
        g,post = field("gain"),field("next_gain")
        assert np.array_equal(g[1:],post[:-1])
        assert np.max(np.abs(slope(x,g)-field("response")))<1e-7
        rate = .06+.30*np.abs(flow(x,g))
        if arm=="ordinary":
            rate.fill(.12)
        assert np.max(np.abs(rate-field("rate")))<1e-12
        rates.append(rate.mean())
        shared = pulse(reference)
        initial.extend(ratio(shared,g[0]))
        final.extend(ratio(shared,post[-1]))
        live.extend(ratio(x,g))
        means.append(avg(post[-1]))
        ceilings.append(np.mean(post==1.45))
        if arm in ("low","local","high"):
            # Turn the centred second harmonic through 90 degrees in space.
            # Orthogonal reflection preserves each visit's mean and variance.
            mode = g @ project
            flipped = g-2*mode
            assert np.allclose(flipped.mean(1),g.mean(1))
            assert np.allclose(flipped.std(1),g.std(1))
            patterns.append(float(np.sum(mode**2)/np.sum((g-g.mean(1,keepdims=True))**2)))
            shifts.append(float(np.mean(np.abs(.06+.30*np.abs(flow(x,flipped))-rate))))
        diffs.append(sum(e["inspect"]*((e["kind"]=="useful")-(e["kind"]=="sham"))
                         for e in events[-72:]))
    quarters = [[sum(e["inspect"] for r in twins for e in r["training"][i:i+72] if e["kind"]==k)
                 for k in ("useful","sham","steady")] for i in range(0,288,72)]
    out[arm] = dict(quarters=quarters,cost=avg(costs),last_gap=diffs,final_gain=means,cap_fraction=avg(ceilings),
                    start_probe=avg(initial),final_probe=avg(final),live=avg(live),
                    above_one=int(np.sum(np.array(live)>1+1e-8)),rate=avg(rates))
    if patterns:
        out[arm].update(second_fraction=avg(patterns),mean_abs_rate_shift=avg(shifts))
    print(arm,out[arm])
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")
