"""Audit what the stored activations encode. No new fits on exam data."""
import json
from pathlib import Path
import numpy as np
from .tuning import Tissue, grow, labels, scores, info, spectrum, modes, SITE


def audit(data):
    x = np.asarray(data["responses"])[:,:16]
    y = labels(len(x))
    q = y[:,0]*y[:,2]
    z = scores(data["heads"]["both"],x)
    indexed = np.where(z[:,2]>0,1,-1)*q
    # Walsh contrasts across the factorial cube, computed within nuisance blocks.
    powers = {}
    for name in ("o","r","q","or","oq","rq","orq"):
        sign = np.prod([dict(o=y[:,0],r=y[:,1],q=q)[i] for i in name],axis=0)
        coef = (x*sign[:,None]).reshape(-1,8,16).mean(1)
        powers[name] = float(np.mean(np.sum(coef**2,axis=1)))
    # Paired specificity. Does the agreement sign follow either flip and
    # survive reversing the recent cue? Compare the same physical episodes.
    cube = (z[:,2]>0).reshape(-1,2,2,2)
    flip = [float((cube!=np.flip(cube,axis=k)).mean()) for k in (1,2,3)]
    def accuracy(k):
        return data["exam"][k]["accuracy"]
    return dict(seed=data["seed"],power=powers,flip=flip,
                indexed=float(np.mean(indexed==y[:,0])),indexed_bits=info(y[:,0],indexed),
                control=accuracy(data["baseline"]),full=accuracy("both"),
                port=accuracy("arrow"),noise=data["noise"]["0.0001"],
                partial=accuracy("rest"),elastic=accuracy("elastic"),
                bits=data["exam"]["both"]["bits"],joint=data["exam"]["both"]["joint"])


def export(folder, output):
    results = []
    for i in (1,2,3):
        data = json.loads((folder/f"seed-{i}.json").read_bytes())
        row = audit(data)
        t = Tissue(grow(data["selected"]["dna"]))
        spec = spectrum(t)
        row.update(drift=spec["drift"],radius=float(max(np.hypot(*p) for p in spec["neural"])))
        results.append(row)
        if i==1:
            rates,v = modes(t)
            f = np.exp(-np.linalg.norm(t.origin[t.cells]-SITE,axis=1)**2/.25)
            f /= np.linalg.norm(f)
            shape = dict(xyz=t.origin.tolist(),cells=t.cells,bonds=list(zip(t.i.tolist(),t.j.tolist())),
                         speed=rates.tolist(),v=v.tolist(),force=f.tolist(),
                         check=spec["susceptibility"],freq=spec["hz"])
    output.write_text("window.TUNING="+json.dumps(dict(results=results,shape=shape),
                      allow_nan=False)+";\n",encoding="utf8")
    print(json.dumps(results,indent=1))


if __name__=="__main__":
    import sys
    export(Path(sys.argv[1]),Path(sys.argv[2]))
