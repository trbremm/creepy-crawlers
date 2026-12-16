"""Learn at the precision at which the receiver lives."""
import json
from pathlib import Path
import numpy as np
from volumes.plastic_port import PlasticPort
from volumes.transport import roll_frame
from .insulation import setup
from .opposed import sample
from .shape_lab import shapes
from .transport_lab import recordings
from .tuning import info


def trial(seed,packets,key=82194):
    t,m,h = setup(seed)
    g = PlasticPort(t,m).geometry
    seq = shapes(seed,packets)
    raw = [*sample(seed,12,420),*sample(seed,32,key),*seq[[0,2,4,5,6,5]]]
    forces = []
    for a,b in zip(raw[::2],raw[1::2]):
        u,v = (roll_frame(g,x) for x in (a,b))
        forces.extend([(v@u-u@v)[:,:,0],(u@v-v@u)[:,:,0]])
    f = np.array(forces)
    y = np.tile([1,-1],len(f)//2)
    s = g.s
    result = {}
    for key,contact in dict(full=f,hundredths=f.round(2),tenths=f.round(1),
                            sign=.01*np.sign(f),dead=.01*np.sign(f)*(abs(f)>=.0001),
                            coarse=.01*np.sign(f)*(abs(f)>=.001)).items():
        x = np.zeros((len(f),16,3))
        for e,(i,j) in enumerate(zip(s.i,s.j)):
            load = .01*contact[:,e]*s.w[e]
            x[:,i] += load
            x[:,j] += load
        path,_ = m.bend(x,np.zeros(len(x)))
        cells = m.cells(path,h)[0]
        center = cells[:24].mean(0)
        z = cells-center
        w = np.linalg.solve(z[:24].T@z[:24]+1e-10*np.eye(16),z[:24].T@y[:24])
        def score(a,b,reader=None):
            out = z[a:b]@w if reader is None else (cells[a:b]-reader["center"])@reader["weights"]
            return dict(correct=int(np.sum((out>0)==(y[a:b]>0))),
                        bits=info(y[a:b],out),output=out.tolist())
        result[key] = dict(weights=w.tolist(),center=center.tolist(),exam=score(24,88),
                           replay=score(88,None),silent=int((np.max(abs(x[24:88]),axis=(1,2))==0).sum()))
        result[key]["original"] = score(24,88,result["full"])
        baseline = result["full"]
        first = (cells[0]-baseline["center"])@baseline["weights"]
        flip = 1 if first>0 else -1
        aligned = dict(center=baseline["center"],weights=flip*np.array(baseline["weights"]))
        result[key].update(orientation=flip,aligned=score(24,88,aligned),
                           aligned_replay=score(88,None,aligned))
    return result


if __name__=="__main__":
    import sys
    packets = recordings()
    for seed in range(1,4):
        key = int(sys.argv[2]) if len(sys.argv)>2 else 82194
        r = trial(seed,packets,key)
        with (Path(sys.argv[1])/f"coarse-{key}-{seed}.json").open("x") as f:
            json.dump(r,f,allow_nan=False)
        print(seed,{k:(v["original"]["correct"],v["orientation"],v["aligned"]["correct"],v["aligned_replay"]["correct"]) for k,v in r.items()})
