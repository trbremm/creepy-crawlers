"""One-choice tests of the value of previously harmless contact writes."""
import sys
import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from pandora.incidental_play import load,arrive
from pandora.incidental import DAMP,strain

board,rows = load()
out = {}
for seed,events in rows.items():
    first = arrive(board,seed,events)
    if first is None:
        continue
    t,brain,world,site,load = first
    history = [i for i,e in enumerate(events[:t-1]) if e["site"]==site]
    choices = np.array([np.linalg.norm(strain(DAMP*load+p)) for p in world[1][site]])
    report = out[seed] = dict(tick=t,history=history,options=choices.tolist())
    for name,omit in (("keep",()),("skip",range(t-1)),("place",history),
                      ("elsewhere",[i for i in range(t-1) if i not in history])):
        b = arrive(board,seed,events,omit)[1]
        decisions = [int(b.approach(world[0][site],strain(load))["request"][0]>0) for _ in range(32)]
        report[name] = dict(first=decisions[0],right=sum(decisions),mean=float(choices[decisions].mean()))
    assert report["keep"]["first"]==int(events[t]["motion"]>0)
    if report["keep"]["first"]!=report["place"]["first"]:
        print(seed,t,history,choices,report["keep"],report["place"])
for name in ("keep","skip","place","elsewhere"):
    print(name,len(out),np.mean([r[name]["mean"] for r in out.values()]))
(here/"forks.json").write_text(json.dumps(out,indent=2)+"\n")
