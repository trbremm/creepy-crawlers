"""Test geometric phase on synthetic deformation and on seven private replays."""
import json
from pathlib import Path
import numpy as np
from volumes.transport import carry, Fibre
from volumes.deformation import Geometry
from volumes.insulation import Seam
from .insulation import setup
from .shape_lab import shapes
from .receiver_cases import recipe, develop, Tissue
from .strain import inputs
from . import t1


def recordings():
    source=t1.history()
    source["records"]=[r for r in source["records"] if 12<=r["id"]<=18]
    return inputs(source)[1]


def loop(seed,theta,radius=.32,direction=1):
    board,_ = develop(recipe(seed))
    t = Tissue(board)
    frames = []
    for angle in theta+direction*np.arange(24)*np.pi/12:
        t.sample([float(radius*np.cos(angle)),float(radius*np.sin(angle))],.1)
        frames.append((t.xyz-t.origin)[t.cells])
    return np.array(frames)


def experiment(seed,packets,cases):
    t,m,h = setup(seed)
    s = Seam(m.mix)
    g = Geometry(t,s)
    frames = loop(seed,0)
    z = carry(g,frames)
    reverse = carry(g,frames[::-1])
    err = float(np.max(abs(z.conj()-reverse)))
    back = carry(g,np.concatenate((frames,frames[::-1])))
    undo = float(np.max(abs(back-1)))
    fibre = Fibre(g)
    for x in frames[:12]:
        fibre.visit(x)
    restored = Fibre.resume(g,json.loads(json.dumps(fibre.snapshot())))
    for x in frames[12:]:
        restored.visit(x)
    if err>1e-9 or undo>1e-9 or not np.array_equal(restored.close(),z):
        raise ValueError("Transport reversal or restart failure")
    data = np.load(cases/f"exam-{seed}.npz")
    def score(w):
        a = s.transmit(data["shape"],w)
        return float(np.mean((m.respond(a,data["probe"],h)>0)==(data["target"]>0)))
    def measures(phase):
        w = phase.real**2
        return dict(mean=float(w.mean()),minimum=float(w.min()),accuracy=score(w),
                    uniform=score(w*0+w.mean()),phase=np.angle(phase).tolist())
    # Earlier mixed cue snapshots lack a physical path between cases.
    # Record one continuous rotating path separately.
    history = shapes(seed,packets)
    rolls = []
    total = np.ones_like(z)
    for x in history:
        a = carry(g,x)
        total *= a
        rolls.append(dict(**measures(a),cumulative=float(np.mean(total.real**2))))
    turns = [float(np.mean((z**i).real**2)) for i in range(25)]
    controls = {str(scale):measures(carry(g,frames,scale)) for scale in (.0005,.001,.002)}
    # Response to a uniform unit pulse at each socket. An odd channel
    # changes sign on reversal. Reuse an independent reference path.
    ref = z.imag
    fresh = [carry(g,loop(seed,a,r)) for a,r in zip(np.arange(8)*np.pi/4,np.linspace(.24,.42,8))]
    projection = [float(v.imag@ref/(np.linalg.norm(v.imag)*np.linalg.norm(ref))) for v in fresh]
    return dict(seed=seed,reverse_error=err,undo=undo,scales=controls,t1=rolls,
                turns=turns,projection=projection,example=frames.tolist())


if __name__=="__main__":
    import sys
    packets = recordings()
    for seed in range(1,4):
        out = experiment(seed,packets,Path(sys.argv[1]))
        with (Path(sys.argv[2])/f"phase-{seed}.json").open("x") as f:
            json.dump(out,f,allow_nan=False)
        print(seed, np.round(out["turns"][:7],3),np.round(out["projection"],2),
              np.round([1-r["mean"] for r in out["t1"]],6),flush=True)
