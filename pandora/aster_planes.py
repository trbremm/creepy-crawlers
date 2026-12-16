"""Recursive harmonic seams. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_planes as mendel
from mendel import aster_turtles_port as prior
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Let's do that. Let the geometry of the disagreement itself determine how a seam divides and what its offspring become, without us prescribing the harmonic decomposition. Run it in the twin."
FILES = ["volumes/aster_planes.mjs", "volumes/aster_survival.mjs", "volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/aster_turtles.mjs", "volumes/aster_glands.mjs", "pandora/aster_planes.mjs",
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
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_planes.mjs") + """
import {run} from './pandora/aster_planes.mjs';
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
    seeds = list(range(1601,1605))
    files = FILES+["mendel/aster_turtles_port.py","mendel/aster_planes.py","pandora/aster_planes.py","mendel/aster_turtles.py","mendel/aster_survival.py","mendel/aster_glands.py","mendel/aster_timing.py"]
    record("request", dict(operation="pandora/aster_planes.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=180, brief="Also consider where which question matters", parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)

    old = prior.grow(prior.write())
    record("control",prior.write())

    def group(offset):
        return batch(board,[dict(seed=s,old=old,check=s==1601) for s in seeds[offset:offset+1]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),1)) for r in part]
    restart = rows[0]["restart"]
    expected = restart.pop("expected")
    if batch(board,[restart]) != [expected]:
        raise ValueError("Timing restart failed")
    record("life1601",dict(history=rows[0]["example"],restart=expected))
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),8) for k in
                 ("cells","longest","stalled","forecast","fixed")}
        refs = trials["learn"]
        stats["learnWins"] = sum(a["fixed"]<b["fixed"] for a,b in zip(refs,runs,strict=True))
        stats["changed"] = sum(sum(x!=y for x,y in zip(a["commands"],b["commands"],strict=True))
                               for a,b in zip(refs,runs,strict=True))
        for k in ("roots","children"):
            stats[k] = sum(r[k] for r in runs)
        report[name] = stats
    locations = [r["locations"] for r in rows]
    record("locations",locations)
    site = {k:mean(r["means"][k] for r in locations) for k in locations[0]["means"]}
    result = dict(means=report,location=site,rotated=True, restart=True, network_attempts=0,
                  missing=["Physical transfer", "Unbounded recursion", "Independent transfer"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
