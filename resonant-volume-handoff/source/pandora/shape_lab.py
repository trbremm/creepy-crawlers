"""Geometry tests, experience transfer and private T1 replay."""
import json
from pathlib import Path
import numpy as np
from volumes.deformation import Geometry, match_budget, norm
from volumes.insulation import Seam
from .insulation import setup, exposure
from .receiver_cases import ROOT, recipe, develop
from .tuning import Tissue


def shapes(seed,packets):
    board,_ = develop(recipe(seed))
    seq = []
    for r in packets:
        t = Tissue(board)
        frames = []
        for sample in r["packets"]:
            t.sample([30*x for x in sample["increment"]],sample["dt"])
            frames.append((t.xyz-t.origin)[t.cells])
        seq.append(frames)
    return np.array(seq)


def dissipation(s,x,c):
    delta = x[...,s.i,:]-x[...,s.j,:]
    energy = np.sum(delta**2,axis=-1)*s.w
    return float((energy*c).sum()/max(1e-30,energy.sum()))


def replay(seed,packets):
    seq = shapes(seed,packets)
    t,m,h = setup(seed)
    s = Seam(m.mix)
    g = Geometry(t,s)
    # Continuous history in the interface, independent sensor episodes.
    imprint = []
    for frames in seq:
        before = s.passage()
        for x in frames:
            s.write(x)
        imprint.append(dict(change=float(norm(s.passage()-before)),
                            mean=float(s.passage().mean()),rms=float(np.sqrt(np.mean(frames**2)))))
    # Two independent exposures. Neither seed tissue sees query labels.
    arms = {}
    for kind in g.measures(seq[0]):
        pair = [match_budget((g.measures(seq[k])[kind]**2).mean(0),.5) for k in (0,2)]
        scores = [[dissipation(s,x,c) for c in pair] for x in seq]
        arms[kind] = dict(scores=scores,choice=[int(np.argmin(z)) for z in scores])
    raw = [exposure(m,seq[k]).passage() for k in (0,2)]
    arms["raw"] = dict(scores=[[dissipation(s,x,c) for c in raw] for x in seq])
    arms["raw"]["choice"] = [int(np.argmin(z)) for z in arms["raw"]["scores"]]
    return dict(imprint=imprint,arms=arms,area=[float(np.linalg.norm(g.cycle(x))) for x in seq])


def compare(seed,seen,test):
    t,m,h = setup(seed)
    s = exposure(m,seen)
    g = Geometry(t,s)
    rot = np.array([[0,0,1],[0,1,0],[-1,0,0]])
    rigid = g.x@rot.T-g.x
    controls = {k:float(v.max()) for k,v in g.measures(rigid).items()}
    controls["carried"] = float(g.measures(rigid,rot[:,2])["kernel"].max())
    x,q,y = (test[k] for k in ("shape","probe","target"))
    budget = float(s.passage().mean())
    result = {}
    for k,a in g.measures(seen).items():
        w = (1-s.rate)**np.arange(len(a)-1,-1,-1)
        c = match_budget(w@(a*a),budget)
        def score(z):
            return float(np.mean((m.respond(s.transmit(x,z),q,h)>0)==(y>0)))
        result[k] = dict(mean=float(c.mean()),accuracy=score(c))
    return dict(rigid=controls,results=result)


def main(folder):
    from .strain import inputs
    from .seam_trials import data
    from . import t1
    source = t1.history()
    source["records"] = [r for r in source["records"] if 12<=r["id"]<=18]
    card,packets = inputs(source)
    if [r["choice"] for r in card["records"]] != ["east","wait","north","wait","east","north","east"]:
        raise ValueError("Recorded sequence changed")
    for seed in range(1,4):
        result = replay(seed,packets)
        print(seed,{k:v["choice"][4:] for k,v in result["arms"].items()},flush=True)
        other = compare(seed,*data(seed))
        print(other,flush=True)
        with (folder/f"shapes-{seed}.json").open("x") as f:
            json.dump(dict(t1=result,synthetic=other),f,allow_nan=False)


if __name__=="__main__":
    import sys
    main(Path(sys.argv[1]))
