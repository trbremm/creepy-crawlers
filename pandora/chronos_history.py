"""Verify the old physical state and replay its real history through frozen receivers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from mendel import fusion
from .fusion_stream import clips
from .chronos import ROOT, SEEDS, score, chronos, worker


def study(seed,path):
    pupil=json.loads((ROOT/f"fusion/chronos/{seed}.json").read_bytes())
    state=json.loads((path/f"seed{seed}.json").read_bytes())
    js="pandora/chronos_history.mjs"
    stages=fusion.grow(fusion.write("ring"))
    history=json.loads(subprocess.check_output(
        ["node","--permission","--allow-fs-read="+js,"--allow-fs-read=volumes/voice.mjs",js],
        input=json.dumps(dict(stages=stages,state=state,seed=seed)).encode(),cwd=ROOT,timeout=120))
    opts=dict(g=chronos.write()["pupil"],model=pupil["model"])
    before=worker(**opts,streams=[history["frames"]],checkpoint=True)["panels"][0]
    saved={m:r["state"] for m,r in before.items()}
    rows=clips(stages[2],state)
    panels=worker(**opts,resume=saved,streams=[r["frames"] for r in rows])["panels"]
    report={}
    for mode in ("ordinary","multiple","both","adaptive","sync","reflex"):
        lag=pupil["lags"][mode]
        events=before[mode]["events"]
        report[mode]=dict(training=score(history["truth"],events,lag),
                          beforeFirstImpact=sum(t<history["truth"][0][0] for t,k in events),
                          leadIn=[t-history["end"] for t,k in events if t>=history["end"]],
                          strict=0,tolerant=0)
        for r,p in zip(rows,panels,strict=True):
            truth=[[0,r["a"]],[r["gap"],r["d"]]]
            for key,slack in (("strict",0),("tolerant",2)):
                report[mode][key]+=score(truth,p[mode]["events"],lag,slack)["exact"]
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("checkpoints",type=Path)
    parser.add_argument("dest",type=Path)
    args=parser.parse_args()
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(lambda seed:study(seed,args.checkpoints),SEEDS[3:]))
    with args.dest.open("x", encoding="utf8") as f:
        json.dump(dict(zip(SEEDS[3:],rows)),f,indent=2)
        f.write("\n")
    for r in rows:
        print(r["both"])
