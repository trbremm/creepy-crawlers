"""Local receptor development. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_receptors as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Let's do that. Let Aster grow his own receptors through deformation and discover for himself what to become sensitive to and where. Include receptors for his own internal states. Run it in the twin. Bonus question: are we using the right space for each job?"
FILES = ["volumes/aster_receptors.mjs", "volumes/aster_survival.mjs", "volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/aster_glands.mjs", "pandora/aster_receptors.mjs",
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
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_receptors.mjs") + """
import {run} from './pandora/aster_receptors.mjs';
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
    seeds = list(range(1701,1709))
    files = FILES+["mendel/aster_receptors.py","pandora/aster_receptors.py","mendel/aster_survival.py","mendel/aster_glands.py","mendel/aster_timing.py"]
    record("request", dict(operation="pandora/aster_receptors.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=180, brief="Local receptors for motion and memory consequences", parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)


    def group(offset):
        return batch(board,[dict(seed=s,check=s==1701) for s in seeds[offset:offset+2]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),2)) for r in part]
    restart = rows[0]["restart"]
    expected = restart.pop("expected")
    if batch(board,[restart]) != [expected]:
        raise ValueError("Timing restart failed")
    record("life1701",dict(history=rows[0]["example"],restart=expected))
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),8) for k in
                 ("cells","longest","stalled","forecast","fixed")}
        refs = trials["adaptive"]
        stats["adaptiveWins"] = sum(a["fixed"]<b["fixed"] for a,b in zip(refs,runs,strict=True))
        stats["changed"] = sum(sum(x!=y for x,y in zip(a["commands"],b["commands"],strict=True))
                               for a,b in zip(refs,runs,strict=True))
        for k in ("grown","shed"):
            stats[k] = sum(r[k] for r in runs)
        report[name] = stats
    held = [r["held"] for r in rows]
    record("held",held)
    scores = {}
    for j,job in enumerate(board["receptors"]["jobs"]):
        scores[job] = {k:mean(r[j]["scores"][k] for r in held) for k in held[0][j]["scores"]}
        for stage in ("half","end"):
            scores[job][stage] = [sum(v) for v in zip(*(life[stage][j]["counts"]
                                  for life in trials["adaptive"]))]
    result = dict(means=report,spaces=board["receptors"]["spaces"],scores=scores,
                  restart=True,network_attempts=0,
                  missing=["Physical transfer","New sensory channels","Independent replication"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
