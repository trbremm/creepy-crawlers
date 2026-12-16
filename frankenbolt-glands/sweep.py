"""Post hoc spatial sensitivity on one relearned founder with archived secretion."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
import torch

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from pandora.endurance_play import learn
from volumes.glands import Glands

torch.set_num_threads(1)
torch.set_grad_enabled(False)
(body,old,c),texture = learn(True)
g = Glands(body.board,2003)
g.tissue,g.interest,g.rng = old.tissue,old.interest,old.rng
g.reach = 1.
g.boredom = float(texture.approach([True])[0])
for pads in ((.5,.5),(1.,0.),(0.,1.),(.5,.5),(0.,0.)):
    g.pressure(pads,np.array([.55,.45]))
state = g.rng.bit_generator.state
rows = json.loads(gzip.decompress((here/"result/lives.json.gz").read_bytes()))
for r in rows:
    d = r["course"]
    if d["seed"]!=903 or not d["plastic"]:
        continue
    for age in ("32","64"):
        g.fluid[:] = r["probes"][age]["fluid"]
        thresholds,choices = [],[]
        for arm in ("long","mean"):
            decisions = []
            for x in range(200,901):
                g.rng.bit_generator.state = state
                decisions.append(1-g.choose(np.array([x/1000,.45]),arm)["depth"])
            choices.append(decisions)
            thresholds.append(200+decisions.index(1) if any(decisions) else None)
        print(d["lasting"],d["refreshing"],age,thresholds,
              int(np.count_nonzero(np.subtract(*choices))))
