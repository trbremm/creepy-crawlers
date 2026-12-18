"""Grow, teach, freeze and challenge a signed Voice contact."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from mendel import artist_pair as mendel, cajal
from escher.ink_modes import targets, pair, transform
from .causal_dream import WORKER, ROOT, SEEDS, node_env, save


def offline(seed,jobs,*,routing=False):
    board=mendel.grow(mendel.write(seed,routing=routing))
    files=["volumes/artist_pair.mjs","volumes/voice.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],
         "--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not reply["attempts"] and len(reply["results"])==len(jobs)
    return reply["results"]


def trial(seed,out):
    labels=[t for t in targets() if t["widths"] in mendel.write(seed)["widths"]
            and t["input"] in ([1,0],[0,1])]
    frozen,birth=offline(seed,[dict(lessons=labels*24,cut={"freeze":cut}) for cut in (False,True)])
    save(out/f"{seed}-contacts.json",frozen)
    rng=np.random.default_rng(seed)
    signals=[[*rng.uniform(-1,1,2),n//2,n-n//2] for n in range(2,98)]
    signals+=[[v,u,r,l] for u,v,l,r in signals]
    lines=[rng.uniform(-1,1,n).tolist() for n in (3,5,8,11,16,25,31,37,75,97)]
    y=np.array([pair(*s) for s in signals])
    modes=["power","live","equal","raw","pool","split","motor","birth"]
    jobs=[dict(saved=birth if mode=="birth" else frozen,signals=signals,lines=lines,
               cut={} if mode in ("live","birth") else {mode:True}) for mode in modes]
    results=offline(seed,jobs)
    assert offline(seed,jobs[:1])==results[:1]
    report={}
    for mode,data in zip(modes,results,strict=True):
        pred=np.array(data["signals"])
        code=max(float(np.max(abs(transform([x])[0]-d["code"]))) for x,d in zip(lines,data["lines"]))
        back=max(float(np.max(abs(np.array(x)-d["back"]))) for x,d in zip(lines,data["lines"]))
        report[mode]=dict(pair=float(np.max(abs(pred-y))),code=code,back=back)
        if mode in ("power","live"):
            np.testing.assert_allclose(pred[:96]*[1,-1],pred[96:],atol=1e-11)
    print(seed,report,flush=True)
    return report


if __name__=="__main__":
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    save(out/"contacts.json",{s:trial(s,out) for s in SEEDS})
