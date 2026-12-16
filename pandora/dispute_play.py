"""Vary one dispute without changing the awake reader, then inspect the dreams."""
import argparse
import copy
import numpy as np
from .disagreement import recipe,disagreement,load,quiet,frozen,disconnect,probe


def run(seed,swap,retain):
    disconnect()
    original,c = load(disagreement.grow(recipe()),seed,swap)
    state = original.gate.rng.bit_generator.state
    i = int(np.argmax(original.conflict))
    print("Sensation and motor",original.address[i],"visits",original.visits[i],
          "partner",original.address[original.partner[i]])
    ring,first,_ = frozen(original,c,state)
    for name,factor in (("normal",1.),("intervention",retain)):
        r = copy.deepcopy(original)
        r.conflict[i] *= factor
        r = quiet(r,"conflict",False)
        after,good,_ = frozen(r,c,state)
        print(name,"per-address dreams",r.counts,"changed",int((after!=ring).sum()),
              "lost",np.flatnonzero(first&~good))
        n = r.counts[i]
        start = sum(r.counts[:i])
        if n:
            print("First and last",r.imagined[start],r.imagined[start+n-1])
        for arm,reader in (("before",original),("after",r)):
            result,_,_ = probe(reader,c,state)
            print(arm,"old and recent requests on fluctuation 5",
                  [[v[5] for v in result["requests"][k]] for k in ("old","recent")])


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed",type=int,default=1553,choices=range(1551,1559))
    p.add_argument("--swap",type=int,choices=(0,1),default=1)
    p.add_argument("--retain",type=float,default=0.)
    args = p.parse_args()
    if not 0<=args.retain<=1:
        p.error("Choose a fraction from zero to one")
    run(**vars(args))
