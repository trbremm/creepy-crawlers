"""Paired independent comparison of checkpoints at three precision boundaries."""
import json
import copy
from pathlib import Path
import numpy as np
from volumes.plastic_port import PlasticPort
from volumes.transport import roll_frame
from .insulation import setup
from .opposed import sample


def run(folder,seed,key=35510):
    t,m,h = setup(seed)
    opposed = json.loads((folder/f"opposed-{seed}.json").read_bytes())["0.001"]
    frames = np.concatenate((sample(seed,12,420),sample(seed,32,key)))
    ports = []
    for a,b in zip(frames[::2],frames[1::2]):
        for first,second in ((a,b),(b,a)):
            p = PlasticPort(t,m)
            for x in (first,second):
                p.compose(roll_frame(p.geometry,x))
            ports.append(p)
    train,ports = ports[:24],ports[24:]
    def fit(mode):
        x = np.array([p.contact(mode) for p in train])
        path,_ = m.bend(x,np.zeros(len(train)))
        features = m.cells(path,h)[0]
        center = features.mean(0)
        z = features-center
        w = np.linalg.solve(z.T@z+1e-10*np.eye(16),z.T@np.tile([1,-1],12))
        return dict(center=center.tolist(),weights=w.tolist())
    ordinary = fit("roll")
    np.testing.assert_allclose(fit("opposed")["weights"],opposed["weights"])
    def score(mode,digits):
        def read(p):
            if mode=="before" and digits is not None:
                p.left,p.right = p.left.round(digits),p.right.round(digits)
                return p.contact("opposed")
            return p.contact("roll" if mode=="single" else "opposed",digits)
        x = np.array([read(copy.copy(p)) for p in ports])
        cp = ordinary if mode=="single" else opposed
        path,_ = m.bend(x,np.zeros(len(ports)))
        y = (m.cells(path,h)[0]-cp["center"])@cp["weights"]
        return dict(correct=int(np.sum((y>0)==np.tile([True,False],32))),
                    silent=int(np.sum(np.max(abs(x),axis=(1,2))==0)))
    return {k:[score(k,d) for d in (None,4,3,2,1)] for k in ("single","opposed","before")}


if __name__=="__main__":
    import sys
    folder = Path(sys.argv[1])
    key = int(sys.argv[2]) if len(sys.argv)>2 else 35510
    results = []
    for seed in range(1,4):
        row = run(folder,seed,key)
        print(seed,[[v["correct"] for v in group] for group in row.values()],flush=True)
        results.append(row)
    with (folder/f"precision-{key}.json").open("x") as f:
        json.dump(results,f)
