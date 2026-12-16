"""Post hoc paired counts and an equal-size shuffled-credit pruning probe."""
from pathlib import Path
import gzip
import json
from statistics import mean,median
import sys
import numpy as np

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here.parent))
from pandora.sleep import checkpoint,life,probe,world
root = here/"result"
board = json.loads((root/"board.json").read_bytes())
train = json.loads(gzip.decompress((root/"training.json.gz").read_bytes()))
forks = json.loads(gzip.decompress((root/"forks.json.gz").read_bytes()))
def group(records,field,arm):
    return {r["seed"]:r for r in records if r[field]==arm}

def compare(a,b,phase):
    delta = [mean(e["strain"] for e in a[s][phase])-mean(e["strain"] for e in b[s][phase]) for s in a]
    return dict(lower=sum(v<0 for v in delta),higher=sum(v>0 for v in delta),
                mean=mean(delta),median=median(delta))

out = {}
for mode in ("uniform","keep","free"):
    out["adaptive_vs_"+mode] = compare(group(train,"mode","adaptive"),group(train,"mode",mode),"events")
for arm in ("wake","replay","prune","both"):
    out[arm+"_vs_rest"] = compare(group(forks,"arm",arm),group(forks,"arm","rest"),"after")

# Intervention on isolated adult copies. Retain the same number and same
# calibration algorithm. Shuffle the credit rows only for picking the cut.
probes = {"ranked":[],"shuffled":[]}
for seed in group(train,"mode","adaptive"):
    b = life(board,seed,"adaptive")
    env = world(seed)
    checkpoint(root/f"adult-{seed}.npz",b)
    t = b.tissue
    orig = (t.address,t.credit,t.rest)
    rng = np.random.default_rng(seed+19000)
    for i in range(9):
        t.address,t.credit,t.rest = orig
        t.scale.fill(1.)
        if i:
            t.credit = rng.permutation(t.credit,axis=0)
        t.prune()
        records = probe(b,env)["records"]
        probes["shuffled" if i else "ranked"].append(
            [mean(e["error"] for e in records if e["zone"]==z) for z in range(3)])
for name,values in probes.items():
    out[name] = np.mean(values,axis=0).tolist()
print(out)
(here/"controls.json").write_text(json.dumps(out,indent=2)+"\n")
