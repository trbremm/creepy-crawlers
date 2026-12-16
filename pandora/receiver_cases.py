"""Fixed snapshots for the receiver school. Time stays inside the evaluator."""
import copy
import json
from pathlib import Path
import numpy as np
from mendel.receiver import pair, develop
from .tuning import Tissue, present, SITE, relay, question, observe

ROOT = Path(__file__).resolve().parents[1]
TRAIN = [.06,.2,.45,.95,1.8]
EXAM = [.1,.3,.6,1.5]


def recipe(seed):
    path = ROOT/f"volumes/results/tuning_20261214/seed-{seed}.json"
    return pair(json.loads(path.read_bytes())["selected"]["dna"])


def examples(board, noise, n, delays, *, angle=0., low=.26, high=.39):
    rng = np.random.default_rng(noise)
    r = relay()
    rows = []
    for _ in range(n):
        a,b = rng.uniform(low,high,2)
        q = rng.uniform(.26,.39)
        theta = angle*(1 if _%2 else -1)
        c,s = np.cos(theta),np.sin(theta)
        gap = rng.uniform(2.4,3.8)
        questions = [question(r,sign*q) for sign in (-1,1)]
        for old in (-1,1):
            parent = Tissue(board)
            present(parent,[float(c*old*a),float(s*old*a)])
            parent.relax(.12)
            parent.pulse(SITE)
            parent.relax(gap-.12)
            for recent in (-1,1):
                live = copy.deepcopy(parent)
                present(live,[float(-s*recent*b),float(c*recent*b)])
                for delay in delays:
                    t = copy.deepcopy(live)
                    t.relax(delay)
                    delta = (t.xyz-t.origin)[t.cells]
                    t.couple()
                    for sign,x in zip((-1,1),questions):
                        rows.append((delta,x,old*sign,delay,observe(t,x)[:16]))
    return {key:np.asarray(values) for key,values in zip(
        ("shape","probe","target","delay","single"),zip(*rows))}


def generate(folder,seed):
    source,_ = develop(recipe(seed))
    for k,noise,n,times in (("train",741,6,TRAIN),("exam",8241,12,EXAM)):
        data = examples(source,noise,n,times)
        np.savez(folder/f"{k}-{seed}.npz",**data)
        print(k,seed,np.std(data["shape"]),np.max(abs(data["shape"])),flush=True)


if __name__=="__main__":
    import sys
    path = Path(sys.argv[1])
    path.mkdir(parents=True,exist_ok=False)
    for seed in range(1,4):
        generate(path,seed)
