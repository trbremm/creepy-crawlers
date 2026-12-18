"""Launch a moving Kraken school and score only after its reports are fixed."""
from pathlib import Path
import gzip
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]


def run(folder,seed,fixture,train=1200,test=600,price=.1,episodes=False,version=1,span=4):
    parent=json.loads((ROOT/'kraken/results/rhythm-v1/genome.json').read_bytes())
    parent['seed']=seed
    genome=dict(parent=parent,seed=seed*53,version=version,explore=.8,floor=6 if version==1 else 2)
    job=dict(span=span,episodes=episodes,genome=genome,layout=seed,fixture=fixture,train=train,test=test,price=price)
    data=subprocess.check_output(['node','kraken/inquiry.mjs'],cwd=ROOT,input=json.dumps(job).encode())
    (folder/f'run{seed}.json.gz').write_bytes(gzip.compress(data,mtime=0))
    print(seed,flush=True)


def main(folder,mode):
    folder.mkdir(exist_ok=True,parents=True)
    designs={
        "a":(1,[1,2,5,6],[3,4,0,7]),
        "b":(1,[1,2,5,6],[3,4,0,7]),
        "c":(1,[3,4,5,6],[0,1,2,7]),
        "d":(2,[3,4,5,6],[0,1,2,7]),
        "e":(2,[1,2,6,7],[4,5,0,3]),
        "f":(2,[0,2,3,5],[6,7,1,4]),
        "h":(4,[0,1,3,4],[5,6,2,5,7,6]),
        "g":(3,[0,1,3,4],[5,6,2,5,7,6]),
    }
    designs["mixed"]=designs["last"]=(5,[0,1,3,4],[5,6,2,5,7])
    designs["compact"]=(6,*designs["g"][1:])
    designs["full"]=designs["g"]
    wide=mode in ("wide","repeat","remove","mixed","last","bare","compact","full")
    fresh=mode in ("fresh","raw") or wide
    designs["raw"]=(2,[0,1,3,4],[5,6,2,7])
    designs["remove"]=designs["raw"]
    designs["bare"]=designs["raw"]
    version,targets,ports=designs["g" if mode in ("fresh","wide","repeat") else mode]
    seeds=[307,419,523] if fresh else [83,109,137]
    if mode in ("repeat","remove","mixed"):seeds=[631,733,839]
    fixture=dict(targets=targets,ports=ports)
    if mode in ("last","bare"):seeds=[941,1051,1153]
    if mode in ("compact","full"):seeds=[1259,1361,1471]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda s:run(folder,s,fixture,episodes=mode!="a",version=version,
            test=1200 if fresh else 600,span=10 if wide else 4),seeds))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
