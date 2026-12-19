"""Generate pressure anatomy separately from the evaluator's hidden worlds."""
import random
from concurrent.futures import ThreadPoolExecutor
from .kraken_routes import ROOT, run
from pathlib import Path
import json
import subprocess
import sys


def world(depth,seed):
    r=random.Random(seed+1000*depth)
    n=2**depth
    labels=[r.sample([-1,1]*(n//2),n) for _ in range(2)]
    unused=[r.sample(range(n),n) for _ in range(2)]
    start=unused[0].pop()
    known=[[start],[]]
    pairs=[]
    while any(unused):
        side=r.choice([k for k in range(2) if unused[k] and known[1-k]])
        pair=[0,0]
        pair[side]=unused[side].pop()
        pair[1-side]=r.choice(known[1-side])
        known[side].append(pair[side])
        pairs.append(tuple(pair))
    seen=set(pairs)
    test=[(i,j) for i in range(n) for j in range(n) if (i,j) not in seen]
    r.shuffle(test)
    assert len(seen)==2*n-1 and len(test)==(n-1)**2
    return dict(depth=depth,seed=seed,start=start,labels=labels,pairs=pairs,
                test=test,shuffle=r.sample(pairs,len(pairs)),
                random=[r.choice([-1,1]) for _ in test])


def grow(folder):
    folder.mkdir(parents=True, exist_ok=False)
    depths=[2,3,4,5,6]
    for name,value in [('genomes',{d:dict(version=1,depth=d) for d in depths}),
                       ('worlds',[world(d,k) for d in depths for k in (11,29,47)])]:
        (folder/(name+'.json')).write_text(json.dumps(value)+'\n')
    host=json.loads((ROOT/'kraken/results/pressure-v2/genome.json').read_bytes())
    host['version']=14
    (folder/'genome.json').write_text(json.dumps(host,indent=2)+'\n')
    for stage in ('train','restart','bridge','order','wide','leaves'):
        subprocess.run(["node","cajal/grove.mjs",folder,stage],cwd=ROOT,check=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda i: run(folder,'grove',i),range(3)))


if __name__=='__main__':
    grow(Path(sys.argv[1]).resolve())
