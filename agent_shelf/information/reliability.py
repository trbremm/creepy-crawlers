"""Contradictory arrows. Reliability is a scoring label hidden from the adder."""
import json
import os
import sys
from itertools import product
import numpy as np
from single import HOME


def run():
    sys.path.insert(0,str(HOME.parents[1]/"fly"))
    import fly
    if os.getenv("CALIB"):
        raise ValueError("Use the original uncalibrated boards")
    result = {}
    zero = np.zeros((1,2))
    for seed in range(4):
        if seed:
            board = fly.Adders(fly.lib.load(f"sum_avg_s{seed}"),1,1,np.random.default_rng(180+seed))
        rows = []
        for signs,agree,swap in product(product((-1,1),repeat=2),(False,True),(False,True)):
            a = np.array([signs])*.25
            b = a if agree else -a
            left,right = (b,a) if swap else (a,b)
            if seed:
                board.h = [board.st[0].zeros(1)]
                for _ in range(10):
                    board.step(zero,zero)
                board.step(left,right)
                z = board.step(zero,zero)
            else:
                z = left+right
            def hits(ref):
                return int((np.sign(z)==np.sign(ref)).sum())
            rows.append(dict(signs=signs, agree=agree, swap=swap, output=z[0].tolist(),
                             ties=int((z==0).sum()), A=hits(a), B=hits(b),
                             left=hits(left), right=hits(right)))
        result[seed] = rows
    return result


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
