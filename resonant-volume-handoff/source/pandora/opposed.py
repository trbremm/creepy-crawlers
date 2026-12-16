"""One stream through two oriented seams. Is common-mode rejection useful?"""
import json
from pathlib import Path
import numpy as np
from .insulation import setup
from .shape_lab import shapes
from .transport_lab import recordings
from volumes.transport import roll_frame
from volumes.plastic_port import PlasticPort


def sample(seed,n,key):
    rng = np.random.default_rng(key)
    packets = []
    for _ in range(n):
        for axis in range(2):
            xy = np.eye(2)[axis]*rng.uniform(.1,.27)
            packets.append(dict(packets=[dict(increment=(xy/30).tolist(),dt=.1) for _ in range(10)]))
    return shapes(seed,packets)


def run(seed,packets):
    t,m,h = setup(seed)
    train = sample(seed,12,420)
    exam = sample(seed,24,9057)
    seq = shapes(seed,packets)
    replay = seq[[0,2,4,5,6,5]]
    out = {}
    for scale in (.0005,.001,.002):
        g = PlasticPort(t,m,scale).geometry
        def ports(rows):
            batch = []
            for a,b in zip(rows[::2],rows[1::2]):
                for first,second in ((a,b),(b,a)):
                    port = PlasticPort(t,m,scale)
                    for x in (first,second):
                        port.compose(roll_frame(g,x,scale))
                    batch.append(port)
            return batch
        def features(batch,digits=None):
            contacts = np.array([port.contact("opposed",digits) for port in batch])
            path,_ = m.bend(contacts,np.zeros(len(contacts)))
            return m.cells(path,h)[0]
        x = features(ports(train))
        center = x.mean(0)
        x -= center
        w = np.linalg.solve(x.T@x+1e-10*np.eye(16),x.T@np.tile([1,-1],12))
        def assess(rows):
            batch = ports(rows)
            scores = {}
            for d in (None,4,3,2,1):
                z = (features(batch,d)-center)@w
                good = int(np.sum((z>0)==(np.tile([1,-1],len(z)//2)>0)))
                scores[str(d)] = dict(correct=good,output=z.tolist())
            return scores
        out[str(scale)] = dict(center=center.tolist(),weights=w.tolist(),
                               synthetic=assess(exam),replay=assess(replay))
    return out


if __name__=="__main__":
    import sys
    packets = recordings()
    for seed in range(1,4):
        results = run(seed,packets)
        with (Path(sys.argv[1])/f"opposed-{seed}.json").open("x") as f:
            json.dump(results,f,allow_nan=False)
        for k,r in results.items():
            print(seed,k,[[v["correct"] for v in r[arm].values()] for arm in ("synthetic","replay")],flush=True)
