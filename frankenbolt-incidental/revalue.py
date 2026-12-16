"""Post hoc frozen first-strain forks. Change only the direction of the load."""
from pathlib import Path
import sys
import json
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
    state = brain.rng.bit_generator.state
    table = out[seed] = dict(tick=t,prior=sorted(set(e["motion"] for e in events[:t-1] if e["site"]==site)))
    for name,body in (("lived",load),("opposite",-load),("neutral",np.zeros(2))):
        brain.rng.bit_generator.state = state
        intents = [brain.approach(world[0][site],strain(body))["request"][0] for _ in range(32)]
        costs = [float(np.linalg.norm(strain(DAMP*body+p))) for p in world[1][site]]
        pick = (np.array(intents)>0).astype(int)
        table[name] = dict(first=int(pick[0]),right=int(pick.sum()),costs=costs,
                           mean=float(np.mean(np.array(costs)[pick])))
        if name=="lived":
            assert intents[0]==events[t]["request"]
    if seed in (4111,4122):
        print(seed,table)
for both in (True,False):
    group = [v for v in out.values() if (len(v["prior"])==2)==both]
    if group:
        print("Both directions experienced",both,len(group))
        print("First turn flipped",sum(v["lived"]["first"]!=v["opposite"]["first"] for v in group))
        for name in ("lived","opposite"):
            print(name,"remaining vs neutral choice",np.mean([v[name]["mean"] for v in group]),
                  np.mean([np.average(v[name]["costs"],weights=[32-v["neutral"]["right"],v["neutral"]["right"]]) for v in group]))
(here/"revalue.json").write_text(json.dumps(out,indent=2)+"\n")
