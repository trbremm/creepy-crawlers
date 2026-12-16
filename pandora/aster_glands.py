"""Paired closed-loop shoeboxes and common-packet forecasting."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean
from mendel import aster_glands as mendel
from . import aster
from .roam import ROOT, digest, save, load

GOAL = "Let's do that. Give Aster the glands and let his internal state modulate deformation, memory and prediction. Run it in the twin. (the moire window is whispering in my brain)"
ARMS = {"beat": {}, **{k: {k: True} for k in (
    "off", "steady", "invert", "mean", "fixed", "rigid", "noReadGain", "noWriteGain")}}


def batch(board, queries):
    cmd = aster.core_command("aster")
    files = ("volumes/aster_glands.mjs", "pandora/aster_glands.mjs",
             "pandora/aster_twin.mjs", "docs/sphero/twin.mjs")
    cmd[2:2] = ["--allow-fs-read="+f for f in files]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "./volumes/aster.mjs" not in prefix:
        raise RuntimeError("Unexpected ring worker")
    cmd[-1] = prefix.replace("./volumes/aster.mjs", "./volumes/aster_glands.mjs") + """
import {examine} from './pandora/aster_glands.mjs';
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  const result=q.queries.map(item=>examine(grow,{board:q.board,...item}));
  if(attempts)throw Error('network');
  console.log(JSON.stringify(result,(_,v)=>{
    if(typeof v==='number'&&!Number.isFinite(v))throw Error('nonfinite');
    return v;
  }));
}"""
    data = json.dumps(dict(board=board, queries=queries), allow_nan=False)
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=data.encode()))


def study(request, folder, verify=False):
    if request != GOAL:
        raise ValueError("Different gland experiment")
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
    seeds = list(range(301, 325))
    sources = ["pandora/aster_glands.py", "pandora/aster_glands.mjs",
               "volumes/aster_glands.mjs", "mendel/aster_glands.py"]
    record("request", dict(operation=sources[0], request=request, hardware=False,
           body="Frankenbolt", seeds=seeds, steps=180, arms=ARMS,
           parent=aster.receipt(aster.GOAL)["source"], board=digest(board),
           source=digest([(ROOT/f).read_text(encoding="utf-8-sig") for f in sources])))
    record("genome", genome)
    parent = aster.twins(seeds, arms={"aster": {}})["aster"]
    base = batch(board, [dict(seed=s, steps=180, cut=ARMS["off"], samples=[],
                              collect=True) for s in seeds])
    for a,b in zip(parent,base,strict=True):
        if any(b[k] != v for k,v in a.items()):
            raise ValueError("Muted glands changed parent")
    packets = [r.pop("packets") for r in base]
    for r in base:
        r["fixedRMSE"] = r["forecast"]

    def arm(name):
        return name,batch(board,[dict(seed=s, steps=180, cut=ARMS[name], samples=p,
                                      check=name=="beat" and s==301)
                                 for s,p in zip(seeds,packets,strict=True)])
    with ThreadPoolExecutor(max_workers=4) as pool:
        trials = dict(pool.map(arm,[name for name in ARMS if name!="off"]))
    trials["off"] = base
    first = trials["beat"][0]
    restart = first.pop("restart")
    expected = restart.pop("expected")
    if batch(board,[dict(**restart,cut={})]) != [expected]:
        raise ValueError("Fresh worker failed to resume")
    record("life301", dict(rows=first.pop("history"), restart=expected))
    record("trials", trials)
    means = aster.summary(trials)
    for name,runs in trials.items():
        means[name]["fixedRMSE"] = round(mean(r["fixedRMSE"] for r in runs),6)
        if any(a["first"]!=b["first"] for a,b in zip(runs,base,strict=True)):
            raise ValueError("Birth changed")
    result = dict(means=means, restart=True, network_attempts=0,
                  missing=["Physical transfer", "Evidence of a spontaneous beat"])
    record("results",result)
    return result


def grow(request,folder):
    return study(request,folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"],folder,True)
