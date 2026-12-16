"""Offline local seam school. Writing only sees displacement snapshots."""
import json
from pathlib import Path
import numpy as np
from .receiver_cases import ROOT, develop, recipe, Tissue
from volumes.receiver import Receiver
from volumes.insulation import Seam


def setup(seed):
    dna = recipe(seed)
    source,board = develop(dna)
    saved = json.loads((ROOT/f"volumes/results/receiver_01/reader-{seed}.json").read_bytes())
    if dna!=saved["recipe"]:
        raise ValueError("Receiver recipe changed")
    return Tissue(source),Receiver(board,dna),saved["learned"]


def exposure(receiver,shapes,scale=.001):
    layer = Seam(receiver.mix,scale)
    for x in shapes:
        layer.write(x)
    return layer


def screen(cases):
    for seed in range(1,4):
        t,m,h = setup(seed)
        train,test = [np.load(cases/f"{k}-{seed}.npz") for k in ("train","exam")]
        x,q,y = (test[k] for k in ("shape","probe","target"))
        for scale in (.0003,.001,.003):
            layer = exposure(m,train["shape"][::2],scale)
            def score(c):
                z = m.respond(layer.transmit(x,c),q,h)
                return round(float(np.mean((z>0)==(y>0))),3)
            c = layer.passage()
            print(seed,scale,round(float(c.mean()),3),score(c),score(c*0+c.mean()),
                  score(np.random.default_rng(42).permutation(c)),score(layer.passage(True)))


if __name__=="__main__":
    import sys
    screen(Path(sys.argv[1]))
