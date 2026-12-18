"""One faulty local crossing on longer braids. No truth enters the graph audit."""
from .duet import anatomy, shutters, specimen, world, route, offline, save, SEEDS
from davinci.ink_graph import audit
import random
import sys
import json
from pathlib import Path


def trial(seed,out):
    saved=json.loads((out/f"{seed}-contacts.json").read_bytes())
    rng=random.Random(seed)
    experiments=[]
    inputs=[]
    for n in (9,17,33):
        xy,edges,_,arcs=specimen(n)
        layers=anatomy(edges,arcs[0][0][0],arcs[-1][0][-1])
        for _ in range(4):
            path,t=world(arcs,[rng.randrange(2) for _ in range(n)])
            start=len(inputs)
            for gate in shutters(layers):
                inputs.append([t[i] for i in gate])
            # Independent center samples, disjoint from the four local contacts.
            centers=[[t[p[len(p)//2]] for p in layer] for layer in layers]
            for i in range(1,n):
                inputs.append(centers[0]+centers[i])
            experiments.append((layers,path[0],start))
    # Batch-evaluate candidate sensors once for the benchmark. The graph
    # sees only the returned bit at each requested index. Count reads,
    # never claim a physical speedup from offline replay.
    sensed,=offline(seed,[dict(saved=saved,cut=dict(power=True),gates=inputs)])
    results=[]
    for layers,truth,start in experiments:
        n=len(layers)-1
        local=sensed[start:start+n]
        def observe(k):
            assert 0<k<=n
            return sensed[start+n+k-1]
        assert route(layers,truth[0],local)==truth
        assert audit(local,observe)[1] is None
        for bad in range(n):
            damaged=local.copy()
            damaged[bad]^=1
            assert route(layers,truth[0],damaged)!=truth
            repaired,found,queries=audit(damaged,observe)
            assert found==bad and route(layers,truth[0],repaired)==truth
            assert len(queries)==n.bit_length()
            results.append(dict(crossings=n,fault=bad,found=found,queries=queries))
        double=local.copy()
        double[0]^=1
        double[-1]^=1
        believed,found,_=audit(double,observe)
        assert found is None and route(layers,truth[0],believed)!=truth
    print(seed,len(results),"repairs",len(experiments),"missed double faults",flush=True)
    return dict(trials=results,missed=len(experiments))


if __name__=="__main__":
    out=Path(sys.argv[1])
    save(out/"audit.json",{s:trial(s,out) for s in SEEDS})
