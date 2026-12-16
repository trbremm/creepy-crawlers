"""Score observed visits directly without importing the live volume."""
import gzip
import json
from pathlib import Path
import numpy as np

root = Path(__file__).parent / "result"
rows = json.loads(gzip.decompress((root/"lives.json.gz").read_bytes()))
counts = {k:0 for k in ("mean","strain","interest","fixed","near")}
costs = {True:[],False:[]}
switches = np.zeros(5,dtype=int)
for r in rows:
    c = r["course"]
    plastic = c["plastic"]
    tests = r["probes"]
    assert len(r["training"]) == 64
    for i,e in enumerate(r["training"]):
        start = np.array(e["before"])
        strain = .16 if e["delivered"] and e["cue"]!=2 else 0.
        need = start+strain
        if e["delivered"] and e["cue"]==0:
            need[c["target"]] = max(0.,need[c["target"]]-.52)
        assert np.allclose(need,e["final"])
        need += (.5 if c["lasting"] != (i>=32) else -.5)*strain
        if c["refreshing"] != (i>=32):
            need -= .24*max(e["bored"]-e["after"],0.)
        need = np.maximum(need,0.)
        assert np.allclose(need,e["rested"])
        costs[plastic].append(need@need)
    for age in ("0","32","64"):
        p = tests[age]
        if not plastic or age=="0":
            assert np.allclose(p["gain"],np.array([[1.],[.17]]))
            assert p["tests"]["long"]==p["tests"]["fixed"]
        if plastic and age!="0":
            a = p["tests"]
            for k in counts:
                counts[k] += int(np.count_nonzero(np.subtract(a["long"],a[k])))
            for source,fluid in zip(p["release"],p["fluid"]):
                assert np.count_nonzero(source)<=12
                assert min(fluid)>0
    if plastic:
        switches += np.abs(np.subtract(tests["32"]["tests"]["long"],tests["64"]["tests"]["long"]))
print("Mean squared deficit sum, adaptive and frozen",*[round(float(np.mean(v)),6) for v in costs.values()])
print("Changed choices of 160", counts)
print("Changes after reversal of 16 per probe",switches)
