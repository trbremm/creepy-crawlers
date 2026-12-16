"""Independent accounting and common-input perturbation probes, outside the live loop."""
import gzip
import json
from pathlib import Path
import numpy as np

here = Path(__file__).parent
root = here/"result"
old = here.parent/"frankenbolt-reinforcers/result"
def read(path):
    return json.loads(gzip.decompress((path/"lives.json.gz").read_bytes()))

baseline = {r["course"]["seed"]:r["training"] for r in read(old) if r["course"]["arm"]=="ordinary"}
rows = read(root)
assert len(rows)==24
scores = json.loads((root/"results.json").read_bytes())
assert scores["ordinary"]==json.loads((old/"results.json").read_bytes())["ordinary"]
xyz = np.array(json.loads((root/"board.json").read_bytes())["volume"]["geometry"]["xyz"])
axis = xyz[:,:2]/np.linalg.norm(xyz[:,:2],axis=1,keepdims=True)
links = np.exp(-np.sum((xyz[:,None]-xyz[None,:])**2,axis=-1)/.32)
links /= links.sum(axis=1,keepdims=True)
gains = {"fade":.8,"unit":1.,"amplify":1.2,"mean":1.}

def flow(x,gain):
    for _ in range(6):
        x = np.tanh(gain*(x @ links.T))
    return x

def pulse(events):
    return ((np.array([e["start"] for e in events]) @ axis.T)**2
            -(np.array([e["rested"] for e in events]) @ axis.T)**2)

out = {}
for arm in scores:
    twins = [r for r in rows if r["course"]["arm"]==arm]
    assert len(twins)==4
    costs,rates,diffs = [],[],[]
    for r in twins:
        c = r["course"]
        events = r["training"]
        assert len(events)==288
        for e,o in zip(events,baseline[c["seed"]],strict=True):
            for key in ("booth","kind","signal","full","start"):
                assert e[key]==o[key]
            if arm=="ordinary":
                assert all(e[k]==v for k,v in o.items() if k!="fields")
            assert e["inspect"]==int(e["request"]>0)
            assert e["cue"]==e["inspect"]*e["signal"]
            go = int(bool(e["delivered"]))
            assert go==1-e["stop_request"]
            need = np.array(e["start"])+.025*e["inspect"]+.08*go
            need[c["target"]] -= .52*go*e["full"]
            assert np.allclose(need,e["rested"],rtol=0,atol=1e-12)
            costs.append(float(need@need))
        x = pulse(events)
        if arm in gains:
            x = flow(x,gains[arm])
        rate = .06+.30*np.abs(x)
        if arm=="mean":
            rate = rate.mean(axis=1,keepdims=True)
        if arm=="ordinary":
            rate.fill(.12)
        assert np.allclose(rate,[e["fields"] for e in events],rtol=0,atol=1e-12)
        rates.append(float(rate.mean()))
        diffs.append(sum(e["inspect"]*((e["kind"]=="useful")-(e["kind"]=="sham"))
                         for e in events[-72:]))
    quarters = [[sum(e["inspect"] for r in twins for e in r["training"][i:i+72] if e["kind"]==k)
                 for k in ("useful","sham","steady")] for i in range(0,288,72)]
    out[arm] = dict(quarters=quarters,cost=round(float(np.mean(costs)),6),
                    rate=round(float(np.mean(rates)),6),last_gap=diffs)
    print(arm,out[arm])

# Compare all gains on the very same pulses, including zero-change visits.
x = pulse([e for events in baseline.values() for e in events])
out["perturbation"] = {}
for gain in (.8,1.,1.2):
    eps = 1e-6
    ratio = np.linalg.norm(flow(x+eps,gain)-flow(x-eps,gain),axis=1)/(2*eps*np.sqrt(x.shape[1]))
    report = dict(rest=round(gain**6,6),mean=round(float(ratio.mean()),6),
                  above=int(np.sum(ratio>1+1e-8)),count=len(ratio))
    out["perturbation"][str(gain)] = report
    print(gain,report)
(here/"audit.json").write_text(json.dumps(out,indent=2)+"\n")

for seed in baseline:
    arms = {r["course"]["arm"]:r["training"] for r in rows if r["course"]["seed"]==seed}
    diffs = [i+1 for i,(u,m) in enumerate(zip(arms["unit"],arms["mean"])) if u["inspect"]!=m["inspect"]]
    print(seed,"first differing inspection",diffs[:1],"total",len(diffs))
