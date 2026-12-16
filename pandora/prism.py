"""Dormant write consequences. No physical deployment."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import prism as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Create a state of the art frankenbolt with findings from 01a27f40-57c0-7911-a121-a0439e10c661 and 01a27169-9b09-7643-829a-ae79f1a92e3e"
FILES = ["volumes/aster_resonance.mjs", "volumes/aster_timing.mjs", "volumes/prism.mjs", "volumes/aster_glands.mjs", "pandora/prism.mjs",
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
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/prism.mjs") + """
import {run} from './pandora/prism.mjs';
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
        raise ValueError("Different Prism request")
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
    seeds = list(range(1201,1217))
    files = FILES + ["pandora/prism.py","mendel/prism.py","mendel/aster_resonance.py",
                     "mendel/aster_glands.py","mendel/aster_timing.py"]
    record("request", dict(operation="pandora/prism.py", request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=240, parent=aster.receipt(aster.GOAL)["source"],
           board=digest(board),source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in files])))
    record("genome", genome)

    def group(offset):
        rows = batch(board,[dict(seed=s,check=s==seeds[0]) for s in seeds[offset:offset+4]])
        restarts = [r.pop("restart") for r in rows]
        expected = [r.pop("expected") for r in restarts]
        if batch(board,restarts) != expected:
            raise ValueError("Prism restart failed")
        for r,proof in zip(rows,expected):
            r["lives"]["prism"]["restart"] = proof
        return rows

    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [r for part in pool.map(group,range(0,len(seeds),4)) for r in part]
    record("life1201",rows[0]["example"])
    trials = {name:[r["lives"][name] for r in rows] for name in rows[0]["lives"]}
    record("trials",trials)
    report = {}
    for name,runs in trials.items():
        stats = {k:round(mean(r[k] for r in runs),8) for k in
                 ("cells","longest","stalled","forecast","fixed")}
        if name == "prism":
            stats["returns"] = sum(r["returns"] for r in runs)
            stats["audit"] = {k:mean(r["audit"][k] for r in runs) for k in ("own","even","shifted")}
        else:
            stats["changed"] = sum(r["changed"] for r in runs)
            stats["prismWins"] = sum(p["fixed"]<r["fixed"] for p,r in zip(trials["prism"],runs))
        report[name] = stats
    result = dict(means=report,restarts=len(rows),network_attempts=0,
                  missing=["Physical transfer","Booth retrieval on rolling body"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
