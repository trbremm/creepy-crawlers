"""Read a need_bridge trace without torch."""
import json
from pathlib import Path
import sys
import numpy as np

trace = json.loads((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("need_bridge.json")).read_text())
for m in ("native","read"):
    print(m,"calibration",sum(c[m]==c["winner"] for c in trace["calibration"]),"/4")
if "rows" not in trace:
    sys.exit()
rows = trace["rows"]
target = np.array([c["winners"] for c in rows])
cross = target[:,0]!=target[:,1]
assert set(map(tuple,trace["train"])).isdisjoint(map(tuple,trace["test"]))
assert len(rows)==8*len(trace["test"])
assert all(c["order"]==i%2 and c["pair"]==i//8 for i,c in enumerate(rows))
values = np.array([c["values"] for c in rows])
decoded = np.array([c["decoded"] for c in rows])
assert np.array_equal(values.argmax(1),target)
print("number MAE",abs(decoded-values).mean(),"correct rankings",(decoded.argmax(1)==target).sum(),"/",target.size)

def report(label,data):
    z = np.array(data)
    ok = z*(1-2*target)>0
    print(label,"correct",ok.sum(),"of",ok.size,"crossed both",ok[cross].all(1).sum(),"of",cross.sum(),
          "whole sets",ok.reshape(-1,16).all(1).sum(),"of",len(trace["test"]))

report("judge alone",[r["vote"] for r in rows])
for m in ("native","raw","judge"):
    for mode in rows[0][m]:
        report(m+" "+mode,[r[m][mode] for r in rows])
for c in rows[2:4]:
    print(c["text"],"vote",c["vote"],"raw",c["raw"]["on"],"judge",c["judge"]["on"])
