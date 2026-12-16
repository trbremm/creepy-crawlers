"""Replay signed two-component arrows through the actual frozen fly adder."""
import json
import os
import sys
import numpy as np
from single import HOME, CUBE
from score import one, joins


def measure(z, q, s):
    signs = np.sign(z)
    truth = np.array(CUBE)[:,:2]*2-1
    return dict(output=z.tolist(), qwen_matches=int((signs==np.sign(q)).sum()),
                facts=int((signs==truth).sum()), ties=int((signs==0).sum()),
                xor=int(((signs.prod(1)==truth.prod(1))).sum()),
                disagreement_hits=int(((np.abs(z)>.25)==(np.sign(s)!=np.sign(q))).sum()))


def run(timing="early"):
    sys.path.insert(0,str(HOME.parents[1]/"fly"))
    import fly
    assert not os.getenv("CALIB")
    base = one()["cubes"]
    data = joins(base)
    q = (2*np.array(data["qwen_direct"])[:,:2]-1)*.25
    sm = np.tanh(np.array([base["ABC_"+k]["logit"] for k in "AB"]).T/2)*.25
    if timing == "exchange":
        q, sm = np.sign(q)*np.abs(sm), np.sign(sm)*np.abs(q)
    report = {}
    for seed in range(4):
        if seed:
            board = fly.Adders(fly.lib.load(f"sum_avg_s{seed}"),1,1,np.random.default_rng(70+seed))
        def step(a,b):
            if not seed:
                return a+b
            board.h = [board.st[0].zeros(1)]
            zero = np.zeros((1,2))
            if timing in ("warm","exchange"):
                for _ in range(10):
                    board.step(zero,zero)
            first = board.step(a[None],b[None])[0].copy()
            return first if timing == "early" else board.step(zero,zero)[0].copy()
        report[seed] = out = {}
        modes = [("graded",sm)] if timing == "exchange" else [("graded",sm),("hard",np.sign(sm)*.25)]
        for mode,s in modes:
            for name,a,b in [("straight",q,s),("one",q,-s),("two",q,-(-s)),
                             ("swap",s,q),("swap_one",s,-q)]:
                z = np.stack([step(u,v) for u,v in zip(a,b)])
                out[mode+"_"+name] = dict(rmse=float(np.sqrt(np.mean(np.sum((z-a-b)**2,axis=1)))),
                                          **measure(z,q,s))
    return report


if __name__ == "__main__":
    timing = sys.argv[1] if len(sys.argv)>1 else "early"
    filename = {"early":"volume.json","delayed":"delayed.json","warm":"warm.json","exchange":"exchange.json"}[timing]
    result = run(timing)
    with (HOME/filename).open("x") as f:
        json.dump(result,f,indent=2)


