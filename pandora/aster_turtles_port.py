"""Recursive harmonic seams. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_turtles_port as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Do it"
FILES = ["volumes/aster_survival.mjs", "volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/aster_turtles.mjs", "volumes/aster_glands.mjs", "pandora/aster_turtles_port.mjs",
         "pandora/aster_twin.mjs", "docs/sphero/twin.mjs"]


def batch(board, queries):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "./volumes/aster.mjs" not in prefix:
        raise RuntimeError("Unexpected ring worker")
    prefix = prefix.replace("function grow(board,saved){", "function grow(board,saved,build=develop){")
    prefix = prefix.replace("develop(board,", "build(board,")
    if prefix.count("build(board,") != 2:
        raise RuntimeError("Unexpected core binding")
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_turtles.mjs") + """
import {run} from './pandora/aster_turtles_port.mjs';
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


def study(request, folder, verify=False):
    if request != GOAL:
        raise ValueError("Different growth request")
    root = Path(folder)
    if not verify:
        root.mkdir(parents=True, exist_ok=False)

    def record(name, value):
        path = root/(name+".json")
        if verify:
            if load(path) != value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path, value)

    genome = mendel.write()
    board = mendel.grow(genome)
    seeds = list(range(1551,1555))
    files = FILES+["mendel/aster_turtles_port.py","pandora/aster_turtles_port.py","mendel/aster_turtles.py","mendel/aster_survival.py","mendel/aster_glands.py","mendel/aster_timing.py"]
    record("request", dict(operation="pandora/aster_turtles_port.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=180, brief="Grow a seam inside a seam when harmonic questions repeatedly disagree", parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)

    def group(offset):
        return batch(board,[dict(seed=s,check=s==1551) for s in seeds[offset:offset+1]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),1)) for r in part]
    restart = rows[0]["restart"]
    expected = restart.pop("expected")
    if batch(board,[restart]) != [expected]:
        raise ValueError("Timing restart failed")
    record("life1551",dict(history=rows[0]["example"],restart=expected))
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),8) for k in
                 ("cells","longest","stalled","forecast","fixed")}
        refs = trials["nested"]
        stats["nestedWins"] = sum(a["fixed"]<b["fixed"] for a,b in zip(refs,runs,strict=True))
        stats["changed"] = sum(sum(x!=y for x,y in zip(a["commands"],b["commands"],strict=True))
                               for a,b in zip(refs,runs,strict=True))
        for k in ("roots","children","active"):
            stats[k] = sum(r[k] for r in runs)
        report[name] = stats
    result = dict(means=report, restart=True, network_attempts=0,
                  missing=["Physical transfer", "Unbounded recursion", "Invented questions"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
