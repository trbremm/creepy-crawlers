"""Reopen #324's saved bodies. Compare identical distal clips at strict and tolerant lags."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from pathlib import Path
from .chronos import ROOT, MODES, SEEDS, chronos, worker, score
from .fusion_stream import clips


def check(seed, folder, warm=False):
    pupil=json.loads((ROOT/f"fusion/chronos/{seed}.json").read_bytes())
    saved=json.loads((folder/f"seed{seed}.json").read_bytes())
    board=chronos.grow(chronos.write())
    rows=clips(board["mesh"],saved)
    prefix=[]
    if warm:
        js="pandora/chronos_prefix.mjs"
        prefix=json.loads(subprocess.check_output(
            ["node","--permission","--allow-fs-read="+js,"--allow-fs-read=volumes/voice.mjs",js],
            input=json.dumps(dict(board=board,state=saved)).encode(),cwd=ROOT,timeout=60))
    panels=worker(g=board["pupil"],model=pupil["model"],streams=[prefix+r["frames"] for r in rows])["panels"]
    results={}
    for r,p in zip(rows,panels,strict=True):
        gap=r["gap"]
        truth=[[0,r["a"]],[gap,r["d"]]]
        block=results.setdefault(gap,{})
        for m in MODES:
            data=block.setdefault(m,dict(count=0,strict=0,tolerant=0,extras=0,misses=0,orderErrors=0))
            n=len(prefix)
            events=[[t-n,k] for t,k in p[m]["events"] if t>=n]
            if warm:
                # Common prefix, including all its echoes, counted separately.
                data["preEmissions"]=len(p[m]["events"])-len(events)
                data["includingPrefix"]=data.get("includingPrefix",0)+int(
                    score([[t+n,k] for t,k in truth],p[m]["events"],pupil["lags"][m],0)["exact"])
            strict=score(truth,events,pupil["lags"][m],0)
            slack=score(truth,events,pupil["lags"][m])
            data["count"]+=1
            data["strict"]+=int(strict["exact"])
            data["tolerant"]+=int(slack["exact"])
            for key in ("extras","misses","orderErrors"):
                data[key]+=slack[key]
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("checkpoints",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--warm",action="store_true")
    args=parser.parse_args()
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(lambda seed:check(seed,args.checkpoints,args.warm),SEEDS[3:]))
    with args.out.open("x", encoding="utf8") as f:
        json.dump(dict(zip(SEEDS[3:],rows)),f,indent=2)
        f.write("\n")
    for m in MODES:
        print(m,*[sum(r[g][m][key] for r in rows for g in r) for key in ("strict","tolerant")])
