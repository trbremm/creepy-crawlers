"""A one-pulse perturbation of a validated stem on fixed histories."""
import gzip,json,math,subprocess
from pathlib import Path
import numpy as np
import torch
from mendel import stem_modes
from volumes.forecast_tree import ForecastTree
from volumes.overlap import Ring
from .octet_roll import ROOT,save
from .lobes import SEEDS

GOAL="Keep exploring. Feel free to use the real bolt. He is perfectly safe in the box"
PARENT=ROOT/"frankenbolt-stem-live"
FILES=["pandora/phase_trace.mjs","volumes/lobes.mjs","volumes/fractal.mjs",
       "volumes/extrapolator.mjs","volumes/inertial_lobes.mjs"]


def inputs(name):
    if isinstance(name,int):
        with gzip.open(PARENT/f"{name}.json.gz") as f:data=json.load(f)
        rows=data["rows"]
        for e in data["events"]:rows[e["t"]+1]["spectra"]=e["overlap"]["spectra"]
        return rows
    from sphero.tree_bolt import acceleration
    path=ROOT/f"results/2026-12-16/octet-shoebox-{name}.jsonl"
    log=[json.loads(line) for line in path.read_text().splitlines()]
    samples={r["ts"]:r["raw"] for r in log if r["event"]=="sample"}
    rows=[]
    for r in log:
        if r["event"]!="command":continue
        ts=r["ts"]
        dt=ts-rows[-1]["ts"] if rows else .1
        assert 0<dt<=.25
        u=r["encoded"]
        rows.append(dict(ts=ts,dt=dt,acceleration=acceleration(samples[ts]),
                         delivered=[u["speed"]*f(u["heading"]) for f in (math.cos,math.sin)]))
    return rows


def replay(board,name):
    cmd=["node","--permission",*["--allow-fs-read="+f for f in FILES],FILES[0]]
    physical=isinstance(name,str)
    rows=inputs(name)
    ring=Ring(board["overlap"])
    trees=[ForecastTree(board["tree"],True) for _ in range(2)]
    with subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(obj):
            print(json.dumps(obj,allow_nan=False),file=proc.stdin,flush=True)
        send(dict(board=board,rows=rows,physical=physical))
        if physical:
            for t in range(board["tree"]["period"],len(rows)-1,board["tree"]["period"]):
                frame=json.loads(proc.stdout.readline())
                assert frame["t"]==t
                roots=frame["roots"]
                signals=[tree.step(root["signal"])["signal"] for tree,root in zip(trees,roots,strict=True)]
                send(ring.overlap(roots,signals)["spectra"])
        data=json.loads(proc.stdout.readline())
        proc.stdin.close()
        if proc.wait()!=0 or data["attempts"]:raise RuntimeError("Replay failed")
    return data


def summarize(trials):
    stats={}
    for lag in (1,4,10,24,25,49,74,99):
        frames=[r["trace"][lag] for r in trials if len(r["trace"])>lag]
        if not frames:continue
        values={k:np.array([f[k] for f in frames])*1000 for k in frames[0]}
        norm=lambda x:np.linalg.norm(x,axis=1)
        stats[str(lag)]=dict(n=len(frames),median_mm_s={k:float(np.median(norm(v))) for k,v in values.items()},
            relative_residual={k:float(np.linalg.norm(v-values["shift"])/max(1e-30,np.linalg.norm(values["shift"])))
                               for k,v in values.items() if k not in ("shift","restored")})
    return stats


def run(folder,verify=False):
    torch.set_num_threads(1)
    card=json.loads((PARENT/"genome.json").read_bytes())
    board=stem_modes.grow(card)
    assert board==json.loads((PARENT/"board.json").read_bytes())
    def check(file,value):
        if verify:
            assert json.loads((folder/file).read_bytes())==value
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/phase_trace.py",body="fixed histories"))
    check("genome.json",card)
    results={}
    for group,names in [("twin",SEEDS),("bolt",["04","05"])]:
        trials=[]
        for name in names:
            record=replay(board,name)
            path=folder/f"{group}-{name}.json.gz"
            if verify:
                with gzip.open(path) as f:assert json.load(f)==record
            else:
                with gzip.open(path,"xt") as f:json.dump(record,f,allow_nan=False)
            trials.extend(record["trials"])
        results[group]=summarize(trials)
    check("results.json",results)
    return dict(replayed=verify,groups=list(results))


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
