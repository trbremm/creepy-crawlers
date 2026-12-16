"""Post hoc replay of the inspection port only. Match all three booths to the same noise."""
import json
import gzip
from pathlib import Path
import sys
import numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from volumes.glands import Glands
if sys.argv[1:]==["--regulation"]:
    from volumes.regulation import Regulate as Inspect
    root = root.parent/"frankenbolt-regulation"
elif sys.argv[1:]==["--stress-flow"]:
    from volumes.stress_flow import Stress as Inspect
    root = root.parent/"frankenbolt-stress-flow"
else:
    from volumes.reinforcers import Inspect
from pandora.reinforcers import TOUCH

board = json.loads((root/"result/board.json").read_bytes())
rows = json.loads(gzip.decompress((root/"result/lives.json.gz").read_bytes()))
out = {}
for row in rows:
    seed,arm = row["course"]["seed"],row["course"]["arm"]
    g = Glands(board,seed+1100)
    reader = Inspect(g,arm)
    def advance():
        # One motor-sheet fluctuation per dock decision.
        g.rng.normal(0,.35,(2,len(g.tissue.axis)))
    for _ in range(96):
        advance()
    counts = np.zeros((4,3),dtype=int)
    for i,e in enumerate(row["training"]):
        start,before,mid,end,rested = (np.array(e[k]) for k in ("start","before","immediate","final","rested"))
        state = g.rng.bit_generator.state
        useful = (seed%2+int(i>=144))%2
        for j,booth in enumerate((useful,1-useful,2)):
            g.rng.bit_generator.state = state
            counts[i//72,j] += reader.ask(TOUCH[booth],start)[0]
        g.rng.bit_generator.state = state
        decision,request = reader.ask(TOUCH[e["booth"]],start)
        assert request==e["request"] and decision==e["inspect"]
        advance()
        g.boredom = e["bored"]
        g.settle(before,mid,end,e["after"],rested)
        assert reader.learn(start,end,rested)==e["fields"]
    out.setdefault(arm,{})[seed] = counts.tolist()
for arm,records in out.items():
    print(arm,np.sum(list(records.values()),axis=0).tolist())
(root/"forks.json").write_text(json.dumps(out,indent=2)+"\n")
