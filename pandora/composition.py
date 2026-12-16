"""Horizon school for a consequence absent from the write stream."""
import json
from pathlib import Path
import subprocess
import numpy as np
from mendel import composition
from volumes.composition import Receptive

ROOT=Path(__file__).resolve().parents[1]
SEEDS=list(range(101,113))
GOAL="Run the next experiment"


def twin(board,probes=None,warm=False,seeds=None):
    files=["pandora/composition.mjs","docs/sphero/twin.mjs","volumes/lobes.mjs",
           "volumes/inertial_lobes.mjs","volumes/extrapolator.mjs","volumes/fractal.mjs"]
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],files[0]]
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,
        input=json.dumps(dict(board=board,seeds=SEEDS if seeds is None else seeds,probes=probes,warm=warm)).encode()))


def learn(board,mode,widths,drift,motor,seed,shift=False):
    net=Receptive(board,mode,widths)
    samples=drift+motor
    rng=np.random.default_rng(seed)
    for _ in range(3):
        for i in rng.permutation(len(samples)):
            row=samples[i]
            value=samples[(i+int(shift))%len(samples)]["y"]
            net.write(row["h"],[row["u"]],[[[0,0],value]])
    restored=Receptive(board,mode,widths)
    restored.rest[:]=net.rest
    def read(model):
        return np.array([model.recall(d["h"],m["u"])[1] for d in drift for m in motor])
    out=read(restored)
    np.testing.assert_array_equal(out,read(net))
    return out


def evaluate(board,case):
    d,m=case["drift"],case["motor"]
    a=np.repeat([x["y"] for x in d],len(m),axis=0)
    b=np.tile([x["y"] for x in m],(len(d),1))
    predictions=dict(blank=np.zeros_like(a),drift=a,motor=b,addition=a+b)
    for mode in board["composition"]["topologies"]:
        for label,widths in zip(("broad","fine","mixed"),board["composition"]["widths"]):
            key=mode+"_"+label
            for shift in (False,True):
                predictions[key+("_shift" if shift else "")]=learn(
                    board,mode,widths,d,m,case["seed"],shift)
    # Only the evaluator sees the combined trials.
    y=np.array(case["hidden"])
    case["predictions"]={k:v.tolist() for k,v in predictions.items()}
    return {k:float(np.mean(np.sum((v-y)**2,axis=1))) for k,v in predictions.items()}


def run(folder,verify=False,warm=False):
    card=composition.write(json.loads((ROOT/"frankenbolt-horizon/oriented/genome.json").read_bytes()))
    board=composition.grow(card)
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:
                raise ValueError(path)
        else:
            path.write_text(json.dumps(value,indent=2,allow_nan=False))
    check("request",dict(request=GOAL,operation="pandora/composition_slip.py" if warm==2 else "pandora/composition_roll.py" if warm else "pandora/composition.py",seeds=SEEDS,
                         body="isolated Horizon tissue, simulated T1",task="combine drift and drive"))
    check("genome",card)
    check("board",board)
    cases=twin(board,warm=warm)
    probes={seed:[] for seed in SEEDS}
    scores={}
    for c in cases:
        scores.setdefault(str(c["traction"]),[]).append(evaluate(board,c))
        for drift in c["drift"]:
            for motor in c["motor"]:
                assert np.linalg.norm(motor["u"])>1e-8
                i=len(probes[c["seed"]])%8
                probes[c["seed"]].append(dict(cue=drift["h"][0],signal=c["predictions"]["local_mixed"][i]))
    peaks=np.array(twin(board,probes,warm))
    summary={}
    for regime,rows in scores.items():
        summary[regime]=dict(rmse={k:float(np.sqrt(np.mean([r[k] for r in rows]))) for k in rows[0]},
            wins={k:sum(r["local_mixed"]<r[k] for r in rows) for k in rows[0]})
    summary["stem"]=dict(changed=int((peaks>1e-10).sum()),count=peaks.size,median_mm_s=float(np.median(peaks)*1000))
    check("trials",cases)
    check("stem",peaks.tolist())
    check("results",summary)
    return dict(replayed=verify,results=summary)


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)
