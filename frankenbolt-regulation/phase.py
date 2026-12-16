"""One-write intervention. The recorded future does not train the counterfactual."""
from pathlib import Path
import sys
import json
import gzip
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from volumes.glands import Glands
from volumes.regulation import Regulate
from pandora.reinforcers import TOUCH

root = here/"result"
board = json.loads((root/"board.json").read_bytes())
rows = json.loads(gzip.decompress((root/"lives.json.gz").read_bytes()))
summary = {}
for r in rows:
    seed,arm = r["course"]["seed"],r["course"]["arm"]
    if arm not in ("low","local","high"):
        continue
    g = Glands(board,seed+1100)
    reader = Regulate(g,arm)
    theta = np.arctan2(reader.axis[:,1],reader.axis[:,0])
    basis = np.column_stack((np.cos(2*theta),np.sin(2*theta)))
    basis -= basis.mean(axis=0)
    project = basis @ np.linalg.pinv(basis)
    def advance():
        g.rng.normal(0,.35,(2,len(theta)))
    for _ in range(96):
        advance()
    flips,shifts = [],[]
    episodes = r["training"]
    for i,e in enumerate(episodes):
        start,end,rested = (np.array(e[k]) for k in ("start","final","rested"))
        decision,request = reader.ask(TOUCH[e["booth"]],start)
        assert request==e["request"]
        advance()
        gain = reader.gain
        flipped = gain-2*(project@gain)
        key = reader.key
        error = reader.axis @ (start-rested)-reader.expected
        trace = reader.learn(start,end,rested)
        assert trace==e["fields"]
        if i+1==len(episodes):
            break
        # Replace just the rate of the last write. Carry forward neither
        # the rotated field nor the alternative inspection decision.
        pulse = (reader.axis @ start)**2-(reader.axis @ rested)**2
        for _ in range(6):
            pulse = np.tanh(flipped*(g.links @ pulse))
        dr = .06+.30*np.abs(pulse)-np.array(trace["rate"])
        saved = reader.memory[0].copy()
        reader.memory[0] += key[:,None]*(dr*error)
        state = g.rng.bit_generator.state
        nxt = episodes[i+1]
        other,sig = reader.ask(TOUCH[nxt["booth"]],np.array(nxt["start"]))
        shifts.append(abs(sig-nxt["request"]))
        if other!=nxt["inspect"]:
            flips.append(i+2)
        reader.memory[0] = saved
        g.rng.bit_generator.state = state
    summary.setdefault(arm,{})[seed] = dict(n=len(shifts),flips=flips,mean_shift=float(np.mean(shifts)))
    print(arm,seed,flips,np.mean(shifts))
(here/"phase.json").write_text(json.dumps(summary,indent=2)+"\n")
