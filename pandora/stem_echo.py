"""Three closed-loop stem lives and fixed-input deformation transplants."""
from concurrent.futures import ThreadPoolExecutor
import gzip,json,subprocess
from pathlib import Path
import numpy as np
import torch
from mendel import stem_echo
from volumes.stem_echo import Echo
from volumes.forecast_tree import ForecastTree
from volumes.overlap import Ring
from .octet_roll import ROOT,save
from .lobes import SEEDS

GOAL="Do it. See if repeated harmonic interference in the stem can become an oriented memory that feeds back into imagination."
PARENT=ROOT/"frankenbolt-stem-live"
DONOR=ROOT/"frankenbolt-horizon/oriented"
TICKS=500


def assay(board,events,memory):
    # Three following writes before each delayed probe. No transient state copied.
    eligible=events[:-3]
    target=np.array([np.subtract(*e["faces"])*board["seam"]["gain"]/2 for e in eligible])
    scores={}
    def score(name,values):
        v=np.asarray(values)
        scores[name]=dict(correct=int(np.sum(np.sum(v*target,axis=1)>1e-14)),
            rms=float(np.sqrt(np.mean(np.sum((v-target)**2,axis=1)))))
    def transplant(source):
        fresh=Echo(board)
        fresh.tissue.rest[:]=source.tissue.rest
        return fresh
    fresh=transplant(memory)
    score("life",[fresh.read(e) for e in eligible])
    score("wrongCue",[fresh.read(eligible[i-1]) for i in range(len(eligible))])
    score("blank",np.zeros_like(target))
    measurements={}
    for name,sequence in dict(single=[1],triple=[1,1,1],alternating=[1,-1,1],
                              reverse=[-1,-1,-1]).items():
        values=[]
        for i,e in enumerate(eligible):
            source=Echo(board)
            for sign in sequence:source.write(e,e["faces"][::sign])
            for later in events[i+1:i+4]:source.write(later,later["faces"])
            values.append(transplant(source).read(e))
        measurements[name]=values
        score(name,values)
    a=np.linalg.norm(np.array(measurements["single"])-target,axis=1)
    b=np.linalg.norm(np.array(measurements["triple"])-target,axis=1)
    # Reverse all incident faces, including distractors. Reverse readout again.
    swap=Echo(board)
    for e in events:swap.write(e,e["faces"][::-1])
    np.testing.assert_array_equal(swap.tissue.rest[0],fresh.tissue.rest[0])
    np.testing.assert_array_equal(swap.tissue.rest[1],-fresh.tissue.rest[1])
    for e in eligible:
        np.testing.assert_array_equal(np.negative(swap.read(e)),fresh.read(e))
    return dict(n=len(eligible),better=int(np.sum(b<a)),scores=scores,values=measurements)


def trial(folder,board,seed,verify):
    files=["pandora/stem_echo.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs","volumes/fractal.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    spec=board["tree"]
    trees=[ForecastTree(spec,True) for _ in range(2)]
    ring=Ring(board["overlap"])
    memory=Echo(board)
    events=[]
    with subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(obj):
            print(json.dumps(obj,allow_nan=False),file=proc.stdin,flush=True)
        def receive():return json.loads(proc.stdout.readline())
        send(dict(board=board,seed=seed,ticks=TICKS))
        for t in range(spec["period"],TICKS,spec["period"]):
            e=receive()
            assert e["t"]==t
            if t==TICKS//2:
                old=memory
                memory=Echo(board,json.loads(json.dumps(memory.tissue.save())))
                assert memory.read(e)==old.read(e)
            e["echo"]=memory.read(e)
            send(e["echo"])
            branches=receive()
            assert branches["t"]==t
            e.update(branches)
            controls=[ForecastTree(spec,True,tree.save()) for tree in trees]
            def route(group,roots):
                arrows=[tree.step(root["signal"])["signal"] for tree,root in zip(group,roots,strict=True)]
                return dict(spectra=ring.overlap(roots,arrows)["spectra"])
            e["full"]=route(trees,e["roots"])
            e["control"]=route(controls,e["cut"])
            send(dict(full=e["full"],cut=e["control"]))
            write=receive()
            assert write["t"]==t+1
            e["faces"]=write["faces"]
            memory.write(e,e["faces"])
            if t==TICKS//2:
                old.write(e,e["faces"])
                np.testing.assert_array_equal(old.tissue.rest,memory.tissue.rest)
            events.append(e)
        data=receive()
        proc.stdin.close()
        if proc.wait()!=0 or data["attempts"]:raise RuntimeError("Twin failed")
    assert events[0]["echo"]==[0,0] and events[0]["branches"]==[0,0] and data["tests"][0]==0
    with gzip.open(PARENT/f"{seed}.json.gz") as f:parent=json.load(f)["rows"]
    assert all(r["request"]==p["request"] for r,p in zip(data["rows"][:51],parent[:51]))
    delta=np.array([np.subtract(r["position"],p["position"]) for r,p in zip(data["rows"],parent,strict=True)])
    assay_data=assay(board,events,memory)
    data.update(events=events,assay=assay_data,memory=memory.tissue.save(),trees=[v.save() for v in trees])
    path=folder/f"{seed}.json.gz"
    if verify:
        with gzip.open(path) as f:assert json.load(f)==data
    else:
        with gzip.open(path,"xt",compresslevel=3) as f:json.dump(data,f,allow_nan=False)
    return dict(**{k:v for k,v in assay_data.items() if k!="values"},
                tips=(np.array([e["branches"] for e in events])>1e-10).sum(axis=0).tolist(),
                motor=sum(v>1e-10 for v in data["tests"]),peak_mm=float(np.linalg.norm(delta,axis=1).max()*1000))


def run(folder,verify=False):
    torch.set_num_threads(1)
    card=stem_echo.write(*[json.loads((p/"genome.json").read_bytes()) for p in (PARENT,DONOR)])
    board=stem_echo.grow(card)
    def check(file,value):
        if verify:
            assert json.loads((folder/file).read_bytes())==value
        else:save(folder/file,value)
    check("request.json",dict(request=GOAL,operation="pandora/stem_echo.py",body="simulated T1",seeds=list(SEEDS)))
    check("genome.json",card)
    check("board.json",board)
    with ThreadPoolExecutor(3) as pool:
        results=dict(zip(map(str,SEEDS),pool.map(lambda s:trial(folder,board,s,verify),SEEDS)))
    check("results.json",results)
    return dict(replayed=verify,cases=len(results))


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
