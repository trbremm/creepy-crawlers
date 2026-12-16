"""Omit only the initial harmless contacts. Both twins learn everything thereafter."""
import json
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from pandora.incidental_play import load,arrive
from pandora.incidental import step,strain

board,rows = load()
out = {}
for seed,events in rows.items():
    first = arrive(board,seed,events)
    if first is None:
        continue
    t = first[0]
    _,brain,world,site,load = arrive(board,seed,events,range(t-1))
    original = [float(np.linalg.norm(strain(np.array(e["after"])))) for e in events]
    twin = original[:t]
    decisions = []
    for i in range(t,len(events)):
        site,load,e = step(brain,world,site,load)
        decisions.append(e["motion"])
        twin.append(float(np.linalg.norm(strain(load))))
    out[seed] = dict(tick=t,live=float(np.mean(original)),omit=float(np.mean(twin)),
                     first=original[t],omit_first=twin[t],motions=decisions,strain=twin[t:])
    if twin[t]!=original[t]:
        print(seed,t,original[t],twin[t],np.mean(original),np.mean(twin))
diff = np.array([r["live"]-r["omit"] for r in out.values()])
print("Only early learning differs. Mean strain after omission",np.mean([r["omit"] for r in out.values()]))
print("Lower / same / higher with early learning",sum(diff<0),sum(diff==0),sum(diff>0))
(here/"carry.json").write_text(json.dumps(out,indent=2)+"\n")
