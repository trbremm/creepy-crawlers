"""Offline shadow conditioning and sensory replay, with the current Yin genome."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

from .partner_thump import CORE, genes, core_command, ROOT, load, save, digest

GOAL="I will try to train him. But try that in simulation first"
SEEDS=(2511,2512,2513)
FILES=("pandora/yin_dream.mjs","docs/sphero/twin.mjs")


def run(board,**args):
    cmd=core_command(CORE)
    cmd[2:2]=["--allow-fs-read="+f for f in FILES]
    prefix,sep,_=cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Missing worker")
    cmd[-1]=prefix+"""
import {trial} from './pandora/yin_dream.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=trial(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    raw=json.dumps(dict(board=board,**args),allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Unexpected goal")
    root=Path(folder)
    if not verify:
        root.mkdir(parents=True)
    def record(name,value):
        file=root/(name+".json")
        if verify:
            if load(file)!=value:
                raise ValueError("Mismatch "+name)
        else:
            save(file,value)
    card=genes.write("spark")
    board=genes.grow(card)
    files=[s.split("=",1)[1] for s in core_command(CORE) if s.startswith("--allow-fs-read=")]
    files+=list(FILES)+["pandora/yin_dream.py","pandora/rings.mjs"]
    record("request",dict(operation="pandora/yin_dream.py",request=request,
           followup="Give him some dreams hehe",body="Frankenbolt",hardware=False,seeds=list(SEEDS),
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("yin",card)
    def arm(raw):
        with ThreadPoolExecutor(max_workers=3) as pool:
            trials=list(pool.map(lambda s:run(board,seed=s,check=s==SEEDS[0],rawEar=raw),SEEDS))
        first=trials[0]
        resumed=run(board,resume=first.pop("resume"),clock=first.pop("clock"),rawEar=raw)
        if resumed!=first["paired"]["replay"]:
            raise ValueError("Fresh process restart mismatch")
        record("raw" if raw else "trials",trials)
        scores=dict(restart=True,network_attempts=0)
        for stage in ("awake","replay"):
            paired=[r["paired"][stage]["contrast"] for r in trials]
            jitter=[r["jitter"][stage]["contrast"] for r in trials]
            scores[stage]=dict(paired=paired,jitter=jitter,
                criterion=all(a>0 and a>b for a,b in zip(paired,jitter)))
        scores["scrambled"]=[r["paired"]["scrambled"]["contrast"] for r in trials]
        for name in ("paired","jitter"):
            scores[name]={k:sum(r[name][k] for r in trials) for k in ("heard","extra","replayHits")}
        return scores
    result=dict(normal=arm(False),raw=arm(True))
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(GOAL,folder,True)
