"""Independent schedule, delivery and pre-feedback paired-choice accounting."""
from pathlib import Path
import gzip
import json
import numpy as np

here = Path(__file__).parent
rows = json.loads(gzip.decompress((here/"result/lives.json.gz").read_bytes()))
assert len(rows)==20
result = {}
for seed in (903,906,913,916):
    twins = [r for r in rows if r["course"]["seed"]==seed]
    assert len(twins)==5
    for events in zip(*(r["training"] for r in twins),strict=True):
        assert len({(e["booth"],e["signal"],e["full"],e["kind"],tuple(e["pads"])) for e in events})==1

for r in rows:
    seed,arm = r["course"]["seed"],r["course"]["arm"]
    events = r["training"]
    assert len(events)==288
    costs,rates = [],[]
    for i,e in enumerate(events):
        good = (seed%2+int(i>=144))%2
        expected = "steady" if e["booth"]==2 else "useful" if e["booth"]==good else "sham"
        assert expected==e["kind"]
        assert e["inspect"]==int(e["request"]>0)
        assert e["cue"]==e["inspect"]*e["signal"]
        go = int(bool(e["delivered"]))
        assert go==1-e["stop_request"]
        need = np.array(e["start"])+.025*e["inspect"]+.08*go
        need[r["course"]["target"]] -= .52*go*e["full"]
        assert np.allclose(need,e["rested"],rtol=0,atol=1e-12)
        costs.append(float(need@need))
        assert (e["fields"] is None)==(i<3)
        if i>=3:
            rates.append(np.mean(e["fields"]["rate"]))
    def gap(block):
        return sum(e["inspect"]*((e["kind"]=="useful")-(e["kind"]=="sham")) for e in block)
    pair,rank,values = {},{},{}
    for name,p in r["return"].items():
        useful,sham = np.array(p)[[seed%2,1-seed%2]]
        if name=="recent":
            useful,sham = sham,useful
        pair[name] = (useful>0)&(sham<=0)
        rank[name] = useful>sham
        values[name] = int(pair[name].sum())
    passed = pair["near"] & pair["recent"] & ~pair["erased"]
    order = rank["near"] & rank["recent"] & ~rank["erased"]
    values.update(strict=int(passed.sum()),first=int(passed[0]),rank=int(order.sum()),
                  first_period_gap=gap(events[72:144]),second_period_gap=gap(events[216:]),
                  cost=float(np.mean(costs)),rate=float(np.mean(rates)))
    result.setdefault(arm,{})[seed] = values
for arm,group in result.items():
    print(arm, {k:round(sum(s[k] for s in group.values())/(4 if k in ("cost","rate") else 1),6)
                for k in next(iter(group.values()))})
    print("seed, period gaps, strict, first",[(seed,s["first_period_gap"],s["second_period_gap"],
                                               s["strict"],s["first"]) for seed,s in group.items()])
(here/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
