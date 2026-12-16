"""Within-lifetime timing plasticity. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_timing as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Let's do that. Let the consequences of remembering deform the timing of the moiré window itself. See if Aster can discover for himself when an experience deserves to become a memory. Run it in the twin."
FILES = ["volumes/aster_timing.mjs", "volumes/aster_glands.mjs", "pandora/aster_timing.mjs",
         "pandora/aster_twin.mjs", "docs/sphero/twin.mjs"]


def batch(board, queries):
    cmd = aster.core_command("aster")
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "./volumes/aster.mjs" not in prefix:
        raise RuntimeError("Unexpected ring worker")
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_timing.mjs") + """
import {run} from './pandora/aster_timing.mjs';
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
        raise ValueError("Different timing request")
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
    seeds = list(range(501,517))
    files = FILES+["pandora/aster_timing.py","mendel/aster_timing.py","mendel/aster_glands.py"]
    record("request", dict(operation="pandora/aster_timing.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=240, parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)

    def group(offset):
        return batch(board,[dict(seed=s,check=s==501) for s in seeds[offset:offset+4]])
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),4)) for r in part]
    restart = rows[0]["restart"]
    expected = restart.pop("expected")
    if batch(board,[restart]) != [expected]:
        raise ValueError("Timing restart failed")
    record("life501",dict(history=rows[0]["example"],restart=expected))
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),7) for k in
                 ("cells","longest","stalled","forecast","secondRMSE")}
        if "audit" in runs[0]:
            audits = [r["audit"] for r in runs]
            stats["matched"] = {k:round(mean(a[k] for a in audits),8) for k in
                                ("own","even","shifted","locked","meanGain")}
            stats["wins"] = {k:sum(a["own"]<a[k] for a in audits) for k in
                             ("shifted","even","locked")}
        report[name] = stats
    result = dict(means=report,restart=True,network_attempts=0,
                  missing=["Physical transfer","Consequences beyond the next forecast"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
