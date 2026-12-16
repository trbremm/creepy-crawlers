"""Spark scale ladder. Only Mendel genomes cross into the offline body."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
from mendel import spark_scale as gene
from .seam_births import core_command, worker
from .roam import ROOT, digest, load, save

GOAL="Try to go big, look for how to upscale spark"
SEEDS=(2601,2602,2603)
FILES=("pandora/spark_scale.mjs","docs/sphero/twin.mjs")


def run(board,task,**kwargs):
    cmd=core_command("spark_scale")
    cmd[2:2]=["--allow-fs-read="+f for f in FILES]
    prefix,sep,_=cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Missing worker")
    cmd[-1]=prefix+"""
import {screen,life,probe,bench} from './pandora/spark_scale.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  const out=q.task==='screen'?screen(q.board.delay):q.task==='bench'?bench(q.board.delay):
    q.task==='probe'?probe(grow,q.board,q.state,q.clock):life(grow,q);
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(out));
}
"""
    raw=json.dumps(dict(board=board,task=task,**kwargs),allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))


def parity(board,packets):
    parent=gene.partner_thump.grow(gene.partner_thump.write("spark"))
    with worker("partner_thump") as call:
        original=call(parent,None,packets)
    with worker("spark_scale") as call:
        muted=call(board,None,packets,unplugDelay=True)
    muted["state"].pop("delay")
    for r in muted["rows"]:
        r.pop("forecast")
    if original!=muted:
        raise ValueError("Unplug failed to restore parent")


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Unexpected goal")
    root=Path(folder)
    if not verify:
        root.mkdir(parents=True)
    def record(name,value):
        path=root/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path,value)
    cards={str(d):gene.write(d) for d in gene.DEPTHS}
    boards={int(k):gene.grow(v) for k,v in cards.items()}
    files=[s.split("=",1)[1] for s in core_command("spark_scale") if s.startswith("--allow-fs-read=")]
    files+=list(FILES)+["pandora/spark_scale.py","mendel/spark_scale.py","pandora/rings.mjs"]
    record("request",dict(operation="pandora/spark_scale.py",request=request,body="Frankenbolt",
        hardware=False,seeds=list(SEEDS),boards=digest(boards),
        source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genomes",cards)
    panels={str(d):run(b,"screen") for d,b in boards.items()}
    record("panels",panels)
    def job(args):
        depth,seed,jitter=args
        b=boards[depth]
        r=run(b,"life",seed=seed,jitter=jitter,check=seed==SEEDS[0] and not jitter)
        if "restart" in r:
            restored=run(b,"probe",**r.pop("restart"))
            if any(r[k]!=v for k,v in restored.items()):
                raise ValueError("Restart drift")
            parity(b,r.pop("parentPackets"))
        return dict(depth=depth,**r)
    with ThreadPoolExecutor(max_workers=3) as pool:
        lives=list(pool.map(job,[(d,s,j) for d in (64,1024) for s in SEEDS for j in (False,True)]))
    record("lives",lives)
    summary={}
    for depth in (64,1024):
        runs=[r for r in lives if r["depth"]==depth]
        summary[str(depth)]={k:[r[k] for r in runs] for k in ("expected","noCue","noMemory")}
        summary[str(depth)]["zTurn"]=[r["zEffect"][5] for r in runs]
    result=dict(summary=summary,network_attempts=0,parentParity=True,restart=True)
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(GOAL,folder,True)


if __name__=="__main__":
    for d in gene.DEPTHS:
        b=gene.grow(gene.write(d))
        print(run(b,"bench"),flush=True)
        if d>=64:
            print(run(b,"life",seed=SEEDS[0],jitter=False,time=True)["cost"],flush=True)
