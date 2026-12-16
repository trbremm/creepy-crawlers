"""Paired rolling worlds. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import prism as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Try in simulation, with lots happening in the environment"
FILES = ["volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/prism.mjs", "volumes/aster_glands.mjs", "pandora/prism_arena.mjs",
         "pandora/aster_twin.mjs", "docs/sphero/twin.mjs"]


def batch(board, queries):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "./volumes/aster.mjs" not in prefix:
        raise RuntimeError("Unexpected ring worker")
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/prism.mjs") + """
import {run} from './pandora/prism_arena.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  const result=q.queries.map(item=>run(grow,q.board,item));
  if(attempts)throw Error('network');
  console.log(JSON.stringify(result,(_,v)=>{
    if(typeof v==='number'&&!Number.isFinite(v))throw Error('nonfinite');
    return v;
  }));
}"""
    data = json.dumps(dict(board=board, queries=queries), allow_nan=False)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data.encode()))



MODES = ("live","mute","constant","quiet")


def panel(seed):
    board = mendel.grow(mendel.write())
    runs = batch(board,[dict(seed=seed,mode=m) for m in MODES]+
                 [dict(seed=seed,mode="live",restart=True)])
    live = runs[0]
    again = runs.pop()
    if live["rows"] != again["rows"] or live["stats"]["final"] != again["stats"]["final"]:
        raise ValueError("restart changed trajectory")
    live["stats"]["checkpoint"] = again["checkpoint"]
    for run in runs[:3]:
        if run["stats"]["first"] != live["stats"]["first"]:
            raise ValueError("different birth")
    return runs


def study(request,folder,verify=False):
    if request!=GOAL:
        raise ValueError("Different arena request")
    folder=Path(folder)
    if not verify:
        folder.mkdir(parents=True,exist_ok=False)
    def record(name,value):
        path=folder/(name+".json")
        if verify:
            if load(path)!=value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path,value)
    seeds=list(range(1601,1607))
    genome=mendel.write()
    board=mendel.grow(genome)
    files=FILES+["pandora/prism_arena.py","pandora/rings.mjs","volumes/aster.mjs",
                 "volumes/curious.mjs","volumes/hypercloud.mjs","volumes/seams.mjs",
                 "volumes/effort.mjs","volumes/resistance.mjs","volumes/critical_stream.mjs",
                 "docs/frankenbolt/tissue.mjs","docs/memory/engine.js"]
    record("request",dict(request=request,operation="pandora/prism_arena.py",body="Frankenbolt",
           hardware=False,seeds=seeds,steps=180,board=digest(board),
           source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome",genome)
    with ThreadPoolExecutor(max_workers=3) as pool:
        worlds=list(pool.map(panel,seeds))
    stats={m:[w[i]["stats"] for w in worlds] for i,m in enumerate(MODES)}
    record("trials",stats)
    for seed,world in zip(seeds,worlds):
        record(str(seed),world[0]["rows"])
    result={}
    for mode,trials in stats.items():
        result[mode]=dict(cells=mean(t["cells"] for t in trials),
            travel=mean(t["travel"] for t in trials),stalled=mean(t["stalled"] for t in trials)/20,
            channels=list(map(sum,zip(*(t["channels"] for t in trials)))),
            silent=sum(t["silent"] for t in trials),
            contacts={k:sum(t["contacts"][k] for t in trials) for k in trials[0]["contacts"]})
    result["matched"]={m:sum(t[m]["changed"] for t in stats["live"]) for m in ("mute","constant")}
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
