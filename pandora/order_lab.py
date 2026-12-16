"""Path orientation, precision, and exchange of completed episodes."""
from pathlib import Path
import json
import numpy as np
from volumes.transport import carry, roll_frame
from volumes.deformation import Geometry
from volumes.insulation import Seam
from .insulation import setup
from .shape_lab import shapes
from .transport_lab import loop, recordings


def compare(g,seq,scale):
    def delta(a,b):
        # Difference between two identical unit probes read after AB and BA.
        return (b@a-a@b)[:,:,0]
    f = [roll_frame(g,x,scale) for x in seq]
    reference = delta(f[0],f[2])
    fresh = [delta(f[i],f[5]) for i in (4,6)]
    single = [roll_frame(g,x,scale,True) for x in (seq[0],seq[2])]
    return dict(rms=float(np.sqrt(np.mean(reference**2))),
                undo=float(np.max(abs(roll_frame(g,seq[0][::-1],scale)@f[0]-np.eye(3)))),
                one_axis=float(np.max(abs(delta(*single)))),
                alignment=[float(np.sum(x*reference)/np.linalg.norm(x)/np.linalg.norm(reference))
                           for x in fresh],
                digits={str(k):float(np.max(abs((f[2]@f[0])[:,:,0].round(k)-
                                                 (f[0]@f[2])[:,:,0].round(k)))) for k in (2,3,4,6)})


def run(seed,packets):
    t,m,_ = setup(seed)
    g = Geometry(t,Seam(m.mix))
    ref = carry(g,loop(seed,0)).imag
    rng = np.random.default_rng(349)
    paths = []
    for _ in range(12):
        theta = rng.uniform(-np.pi,np.pi)
        radius = rng.uniform(.21,.43)
        paths.append([float(carry(g,loop(seed,theta,radius,d)).imag@ref) for d in (1,-1)])
    seq = shapes(seed,packets)
    return dict(seed=seed,paths=paths,correct=int((np.array(paths)*[1,-1]>0).sum()),
                orders={str(k):compare(g,seq,k) for k in (.0005,.001,.002)})


if __name__=="__main__":
    import sys
    packets = recordings()
    for seed in range(1,4):
        result = run(seed,packets)
        with (Path(sys.argv[1])/f"order-{seed}.json").open("x") as f:
            json.dump(result,f,allow_nan=False)
        print(seed,result["correct"],result["orders"]["0.001"],flush=True)
