"""One donor. No reset, event separator or order label on the material path."""
from pathlib import Path
import json
import numpy as np
from .insulation import setup
from .receiver_cases import recipe,develop,Tissue
from .transport_lab import recordings
from volumes.plastic_port import PlasticPort
from volumes.transport import increments


def path(board,events,gap,tail,mask=False,third=(-.12,-.12)):
    t = Tissue(board)
    frames = []
    distractor = [(list(third),.1)]*6 if mask else []
    for part in (events[0],[([0.,0.],.1)]*gap,events[1],distractor,[([0.,0.],.1)]*tail):
        for v,dt in part:
            t.sample(v,dt)
            frames.append((t.xyz-t.origin)[t.cells])
    return np.array(frames)


def run(seed,packets,mask=False):
    board,_ = develop(recipe(seed))
    t,m,h = setup(seed)
    def cases(n,key,delays,real=False):
        rng = np.random.default_rng(key)
        rows = []
        for i in range(n):
            if real:
                events = [[[(np.array(r["increment"])*30).tolist(),r["dt"]]
                           for r in packets[k]["packets"]] for k in ((0,2),(4,5),(6,5))[i]]
            else:
                events = [[((np.eye(2)[axis]*a).tolist(),.1)]*6
                          for axis,a in enumerate(rng.uniform(.1,.27,2))]
            for gap in delays:
                for order in (events,events[::-1]):
                    frames = path(board,order,gap,80 if mask else 22,mask)
                    p = PlasticPort(t,m)
                    for rot in increments(p.geometry,frames,close=False):
                        p.compose(rot)
                    for x in frames:
                        p.fibre.visit(x)
                    rows.append(dict(opposed=p.contact("opposed"),turn=p.contact("turn"),
                                     sign=np.sign(p.contact("opposed"))*.0001,
                                     final=frames[-1],mean=frames.mean(0)))
        return {k:np.stack([r[k] for r in rows]) for k in rows[0]}
    train = cases(6,313,[1,9])
    test = cases(8,841,[0,4,15])
    real = cases(3,0,[0,4,15],True)
    result = {}
    for k in train:
        def cells(x):
            u,_ = m.bend(x,np.zeros(len(x)))
            return m.cells(u,h)[0]
        x = cells(train[k])
        center = x.mean(0)
        x -= center
        w = np.linalg.solve(x.T@x+1e-10*np.eye(16),x.T@np.tile([1,-1],len(x)//2))
        def evaluate(z):
            pred = (cells(z[k])-center)@w
            good = (pred>0)==np.tile([True,False],len(pred)//2)
            return dict(correct=good.reshape(-1,3,2).sum((0,2)).tolist(),output=pred.tolist())
        result[k] = dict(exam=evaluate(test),replay=evaluate(real),center=center.tolist(),weights=w.tolist())
    return result


if __name__=="__main__":
    import sys
    packets = recordings()
    mask = "--mask" in sys.argv
    for seed in range(1,4):
        out = run(seed,packets,mask)
        name = "masked" if mask else "continuous"
        with (Path(sys.argv[1])/f"{name}-{seed}.json").open("x") as f:
            json.dump(out,f,allow_nan=False)
        print(seed,{k:(v["exam"]["correct"],v["replay"]["correct"]) for k,v in out.items()},flush=True)
