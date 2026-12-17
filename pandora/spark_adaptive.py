"""Mendel-grown selective Spark. No model or robot is needed for the audit."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
import json
import subprocess
from mendel import spark_adaptive as gene
from .seam_births import core_command, worker
from .roam import ROOT, digest, save, load

GOAL="Let's do that. Give the 65k Spark selective recall, dreams and adaptive effort. Try it in simulation first"
CORE="spark_adaptive"
SEEDS=(2701,2702,2703)
FILES=("pandora/spark_adaptive.mjs","docs/sphero/twin.mjs")


def run(board,**args):
    cmd=core_command(CORE)
    cmd[2:2]=["--allow-fs-read="+f for f in FILES]
    prefix,sep,_=cmd[-1].partition("for await(const line")
    if not sep or "dream:core.dream" not in prefix:
        raise ValueError("Missing offline links")
    cmd[-1]=prefix+"""
import {school,life,probes} from './pandora/spark_adaptive.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  const out=q.state?probes(grow,q.board,q.state,q.k):q.school?
    ['stable','irregular','shift'].map(kind=>school(q.board,q.seed,kind)):life(grow,q);
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(out));
}
"""
    raw=json.dumps(dict(board=board,**args),allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=raw))


def parity(board,packets):
    parent=gene.spark_scale.grow(gene.spark_scale.write(64))
    with worker("spark_scale") as old:
        original=old(parent,None,packets)
    with worker(CORE) as new:
        muted=new(board,None,packets,maximum=True,fixedEffort=True)
        blank=new(board,None,packets,noWrite=True)
    for r in muted["rows"]:
        r.pop("effort")
    child=muted["state"].pop("adaptive")
    original["state"].pop("delay")
    if original!=muted or not child["sheet"]["joint"]:
        raise ValueError("Parent mismatch")
    if any(any(r["forecast"]) or r["effort"]["gain"]!=1 for r in blank["rows"]):
        raise ValueError("Write cut failed")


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
    card=gene.write()
    board=gene.grow(card)
    files=[s.split("=",1)[1] for s in core_command(CORE) if s.startswith("--allow-fs-read=")]
    files+=list(FILES)+["pandora/spark_adaptive.py","mendel/spark_adaptive.py","pandora/rings.mjs"]
    record("request",dict(operation="pandora/spark_adaptive.py",request=request,body="Frankenbolt",
           hardware=False,seeds=list(SEEDS),board=digest(board),
           source=digest([core_command(CORE)[-1]]+[(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome",card)
    modes=("adaptive","fixed","parent")
    def job(args):
        seed,mode=args
        row=run(board,seed=seed,mode=mode,check=seed==SEEDS[0])
        if "restart" in row:
            if run(board,**row.pop("restart"))!=row["probe"]:
                raise ValueError("Restart mismatch")
            parity(board,row.pop("packets"))
        return row
    with ThreadPoolExecutor(max_workers=3) as pool:
        tests=[r for group in pool.map(lambda s:run(board,seed=s,school=True),SEEDS) for r in group]
        record("school",tests)
        lives=list(pool.map(job,[(s,m) for s in SEEDS for m in modes]))
    record("lives",lives)
    report=dict(restart=True,parentParity=True,noWrite=True,network_attempts=0)
    for mode in modes:
        runs=[r for r in lives if r["mode"]==mode]
        report[mode]={phase:{k:round(mean(r[phase][k] for r in runs),6) for k in ("motor","speed","error")}
                      for phase in ("pre","drag","recovery")}
    report["score"]={mode:[round(mean(r["runs"][mode]["all"][i] for r in tests),8) for i in range(5)]
                     for mode in ("none","uniform","priority")}
    record("results",report)
    return report


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(GOAL,folder,True)
