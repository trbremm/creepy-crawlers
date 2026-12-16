"""Paired tests of unlabelled material exposure on a frozen reader."""
import json
from pathlib import Path
import numpy as np
from .insulation import setup, exposure
from .receiver_cases import examples, develop, recipe
from .tuning import info
from volumes.insulation import Seam

TIMES = [.075,.25,.72,1.35]


def data(seed):
    source,_ = develop(recipe(seed))
    seen = examples(source,507,8,TIMES,low=.23,high=.42)
    test = examples(source,7319,12,TIMES,low=.23,high=.42)
    return seen["shape"][::2],test


def trial(seed,seen,test):
    t,m,h = setup(seed)
    x,q,y = (test[k] for k in ("shape","probe","target"))
    s = exposure(m,seen)
    c = s.passage()
    uniform = c*0+c.mean()
    # The same rule on the receiver's motion, without question or labels.
    bent,_ = m.bend(seen,np.zeros(len(seen)))
    feedback = exposure(m,bent[-1])
    rng = np.random.default_rng(411)
    arms = dict(local=c,uniform=uniform,closed=c*0,open=c*0+1,tensor=s.passage(True),
                reverse=exposure(m,seen[::-1]).passage(),feedback=feedback.passage())
    for k in range(24):
        arms["shuffle"+str(k)] = rng.permutation(c)
    rows = {}
    noise = rng.normal(size=x[::2].shape).repeat(2,axis=0)
    missing = (rng.random((len(x)//2,16,1))<.2).repeat(2,axis=0)
    for name,z in dict(clean=x,light=x+.0001*noise,noisy=x+.0005*noise,
                       missing=x*(~missing)).items():
        def assess(w):
            a = s.transmit(z,w)
            score = m.respond(a,q,h)
            return dict(accuracy=float(np.mean((score>0)==(y>0))),
                        bits=info(y,score),rmse=float(np.sqrt(np.mean((a-x)**2))))
        summary = {k:assess(w) for k,w in arms.items()}
        # An intentionally favourable control gets to pick a uniform gain on this very test.
        summary["oracle"] = {k:assess(uniform*0+k/10) for k in range(11)}
        rows[name] = summary
    edges = np.stack((s.i,s.j),1)
    return dict(seed=seed,edges=edges.tolist(),fabric=s.fabric.tolist(),passage=c.tolist(),
                mean=float(c.mean()),rows=rows)


def main(folder):
    folder.mkdir(parents=True,exist_ok=False)
    for seed in range(1,4):
        seen,test = data(seed)
        result = trial(seed,seen,test)
        (folder/f"seam-{seed}.json").write_text(json.dumps(result,allow_nan=False),encoding="utf8")
        for name,d in result["rows"].items():
            print(seed,name,[round(d[k]["accuracy"],3) for k in ("local","uniform","closed","open","tensor","feedback")],
                  round(d["local"]["rmse"]*1e6),round(min(v["rmse"] for v in d["oracle"].values())*1e6),flush=True)


if __name__=="__main__":
    import sys
    main(Path(sys.argv[1]))
