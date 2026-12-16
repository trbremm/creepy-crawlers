"""Pandora's closed-loop T1 school and independent fixed-trace checks."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from statistics import mean

from mendel import aster
from .bolt_catalogue import recipe
from .roam import load, rows, ROOT, digest, save
from .seam_births import core_command, worker

GOAL="Create a new state of the art brain for frankenbolt that consolidates all the best results from today's research"
ARMS={"strong":{}, "effort":{}, "soft":{}, "aster":{}, "silent":{"silent":True},
      "flat":{"flat":True}, "uncorrected":{"forecast":True}, "fast":{"short":True}}


def twins(seeds, steps=180, arms=ARMS):
    def run(item):
        name,cut=item
        core,board=recipe(name if name in ("strong","effort","soft","spark") else "aster")
        if name.startswith("gain-"):
            board=aster.grow(aster.write(float(name[5:])))
        cmd=core_command(core)
        # Reuse the production ring worker's grow function unchanged.
        prefix,sep,_=cmd[-1].partition("for await(const line")
        if not sep:
            raise RuntimeError("ring worker changed")
        cmd[2:2]=["--allow-fs-read=pandora/aster_twin.mjs","--allow-fs-read=docs/sphero/twin.mjs"]
        cmd[-1]=prefix+"""
import {trial} from './pandora/aster_twin.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  const runs=q.seeds.map(seed=>trial(grow,q.board,seed,q.cut,q.steps));
  if(attempts)throw Error('network');
  console.log(JSON.stringify(runs));
}"""
        msg=dict(seeds=list(seeds),board=board,cut=cut,steps=steps)
        raw=subprocess.check_output(cmd,cwd=ROOT,input=json.dumps(msg,allow_nan=False).encode())
        return name,json.loads(raw)
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(run,arms.items()))


def summary(data):
    return {name:{k:round(mean(row[k] for row in runs),6)
            for k in ("cells","stalled","longest","travel","powered","forecast","baseline")
            if runs[0][k] is not None} for name,runs in data.items()}


def traces():
    core,board=recipe("aster")
    reports=[]
    for i in range(1,5):
        seq=[r["sample"] for r in rows(ROOT/f"frankenbolt-effort/run-{i}/window-01.jsonl")[1:]]
        mid=len(seq)//2
        with worker(core) as run:
            full=run(board,None,seq)
            first=run(board,None,seq[:mid])
            controls={k:run(board,None,seq,**{k:True}) for k in ("silent","forecast","motor","freeze")}
        with worker(core) as run:
            next_half=run(board,first["state"],seq[mid:])
        if (first["rows"]+next_half["rows"]!=full["rows"] or next_half["state"]!=full["state"]
                or any(r["speed"] for r in controls["motor"]["rows"])
                or controls["freeze"]["state"]["aster"]["writes"]):
            raise ValueError("Restart, motor or learning isolation failed")
        rec=[r["aster"] for r in full["rows"] if r["aster"]["error"] is not None]
        def rms(k):
            return round(mean(r[k] for r in rec)**.5,6)
        changes={k:sum(a["actions"]["roll"]!=b["actions"]["roll"]
                      for a,b in zip(full["rows"],controls[k]["rows"],strict=True))
                 for k in ("silent","forecast")}
        reports.append(dict(run=i,frames=len(seq),writes=len(rec),restart=True,
                            forecast=rms("error"),baseline=rms("baseline"),changed=changes,
                            state=digest(full["state"])))
    return reports


def receipt(request):
    if request!=GOAL:
        raise ValueError("This school is for the Aster consolidation goal")
    files=["mendel/aster.py","pandora/aster.py","pandora/aster_twin.mjs","pandora/rings.mjs",
           "pandora/seam_births.py","docs/frankenbolt/tissue.mjs","docs/memory/engine.js",
           "docs/sphero/twin.mjs"]+["volumes/"+name+".mjs" for name in
           ("aster","hypercloud","effort","critical_stream","resistance","seams","curious")]
    return dict(operation="pandora/aster.py",request=request,body="Frankenbolt",hardware=False,
                source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files]),
                boards={k:digest(recipe(k)[1]) for k in ("aster","strong","soft","effort")},
                development=list(range(1,5)),exam=list(range(101,113)),seconds=18)


def run(folder,request,verify):
    root=Path(folder)
    def record(name,value):
        path=root/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch: "+name)
        else:
            save(path,value)
    cfg=receipt(request)
    record("request",cfg)
    record("genome",aster.write())
    dev=twins(cfg["development"],arms={"gain-"+str(c):{} for c in aster.STRENGTHS})
    record("development",summary(dev))
    result=twins(cfg["exam"])
    for a,b in zip(result["aster"],result["strong"],strict=True):
        if a["first"]!=b["first"]:
            raise ValueError("First action changed")
    for a,b in zip(result["silent"],result["strong"],strict=True):
        if any(a[k]!=b[k] for k in ("path","travel","stalled","cells")):
            raise ValueError("Silent control did not recover Storm")
    record("trials",result)
    trace=traces()
    record("replay",trace)
    means=summary(result)
    report=dict(means=means,selected="aster",
                most_ground=max(means,key=lambda k:means[k]["cells"]),
                least_stalled=min(means,key=lambda k:means[k]["stalled"]),
                restart_frames=sum(t["frames"] for t in trace),network_attempts=0,
                missing=["Physical transfer","Independent verification on other bodies"])
    record("results",report)
    return report


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    Path(folder).mkdir(parents=True,exist_ok=False)
    return run(folder,request,False)


def verify(folder):
    return run(folder,load(Path(folder)/"request.json")["request"],True)
