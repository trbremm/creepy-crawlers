"""Isolate selectivity with equal experience and identical maintenance pressure."""
import sys
import json
import gzip
from pathlib import Path
import numpy as np

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here.parent))
from pandora.sleep import checkpoint,life,probe,world
from volumes.oriented import Tissue
root = here/"result"
board = json.loads((root/"board.json").read_bytes())
rows = json.loads(gzip.decompress((root/"training.json.gz").read_bytes()))
pairs = []
for r in rows:
    if r["mode"]!="adaptive":
        continue
    seed = r["seed"]
    env = world(seed)
    b = life(board,seed,"adaptive")
    _,_,heat = checkpoint(root/f"adult-{seed}.npz",b)
    t = b.tissue
    orig = t.rest.copy()
    # Contrast equal mean fractional decay, same input field, fixed bodily heat.
    t.maintain(heat,"adaptive")
    local = t.rest.copy()
    t.rest = orig.copy()
    t.maintain(heat,"uniform")
    flat = t.rest.copy()
    t.rest = orig
    groups = [[] for _ in t.address]
    for i,e in enumerate(r["events"]):
        z,j,side = i//80,e["site"],e["side"]
        h = np.zeros_like(b.stationary)
        h[0] = env[0][z][0][j]
        weights = t.key(h,b.motors[side])
        assert weights.max()>t.cfg["match"]
        groups[weights.argmax()].append((e["fixed"],z))
    removed = set(np.argsort(t.credit.mean(1),kind="stable")[:len(t.address)//4])
    for idx,group in enumerate(groups):
        assert group
        labels = {fixed for fixed,z in group}
        def kept(x):
            return float(np.mean(x[0,idx]/orig[0,idx]))
        pairs.append(dict(seed=seed,n=len(group),stable=group[0][0] if len(labels)==1 else None,
                          old=all(z==0 for fixed,z in group),removed=idx in removed,
                          local=kept(local),uniform=kept(flat),credit=float(t.credit[idx].mean())))
    t.prune()
    assert len(t.address)==len(groups)-len(removed)
    assert np.array_equal(t.rest,orig[:,[i for i in range(len(groups)) if i not in removed]])
    assert len([p for p in pairs if p["seed"]==seed])==len(groups)
for label in (True,False,None):
    group = [p for p in pairs if p["stable"] is label]
    print("stable, total, removed, old removed",label,len(group),sum(p["removed"] for p in group),
          sum(p["old"] and p["removed"] for p in group))
for n in (1,2,3,4,5,6):
    for stable in (True,False):
        group = [p for p in pairs if p["stable"]==stable and (p["n"]==n if n<6 else p["n"]>=6)]
        if group:
            print(n,stable,len(group),*[round(float(np.mean([p[k] for p in group])),6)
                                      for k in ("credit","local","uniform")])
(here/"selection.json").write_text(json.dumps(pairs,indent=2)+"\n")
