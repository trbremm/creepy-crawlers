"""Learning local coordinates. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_chart as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Do that. But before, check latest developments"
FILES = ["volumes/aster_receptors.mjs", "volumes/aster_chart.mjs", "volumes/aster_survival.mjs", "volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/aster_glands.mjs", "pandora/aster_chart.mjs",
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
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_chart.mjs") + """
import {run} from './pandora/aster_chart.mjs';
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
    seeds = list(range(1801,1809))
    files = FILES+["mendel/aster_receptors.py","mendel/aster_chart.py","pandora/aster_chart.py","mendel/aster_survival.py","mendel/aster_glands.py","mendel/aster_timing.py"]
    record("request", dict(operation="pandora/aster_chart.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=180, brief="Let experience deform the coordinates in which Aster asks each question", parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)


    def group(offset):
        return batch(board,[dict(seed=s,check=s==1801) for s in seeds[offset:offset+2]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),2)) for r in part]
    restart = rows[0]["restart"]
    expected = restart.pop("expected")
    if batch(board,[restart]) != [expected]:
        raise ValueError("Timing restart failed")
    record("life1801",dict(history=rows[0]["example"],restart=expected))
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),8) for k in
                 ("cells","longest","stalled","forecast","fixed")}
        refs = trials["plastic"]
        stats["plasticWins"] = sum(a["fixed"]<b["fixed"] for a,b in zip(refs,runs,strict=True))
        stats["changed"] = sum(sum(x!=y for x,y in zip(a["commands"],b["commands"],strict=True))
                               for a,b in zip(refs,runs,strict=True))
        report[name] = stats
    held = [r["held"] for r in rows]
    record("held",held)
    scores = {}
    for j,job in enumerate(("motion","signed","magnitude")):
        scores[job] = {k:round(mean(r[j]["scores"][k] for r in held),8)
                       for k in held[0][j]["scores"]}
        scores[job]["degrees"] = mean(r[j]["angle"] for r in held)
        scores[job]["wins"] = {k:sum(r[j]["scores"]["plastic"]<r[j]["scores"][k] for r in held)
                               for k in ("fixed","body","relation","baseline","otherJob","otherSite")}
    result = dict(means=report,scores=scores,restart=True,network_attempts=0,
                  missing=["Physical transfer","Independent replication"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
