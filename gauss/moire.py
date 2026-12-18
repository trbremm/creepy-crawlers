"""Spatial pressure sweeps on the frozen pressure-value pupils."""
import argparse
import json
import subprocess
from pathlib import Path
from pandora.pressure_brain import ROOT, SOURCES, SEEDS, mendel


def sweep(n=64, amp=.11, cycles=8):
    if n not in (32,64,128) or cycles not in (6,8,10) or not 0 < amp <= .2:
        raise ValueError("Outside calibrated sweep")
    pupils = []
    for seed in SEEDS:
        p = json.loads((ROOT/f"gauss/pressure-value/pupil-{seed}.json").read_bytes())
        pupils.append(dict(board=mendel.grow(p["gene"]),state=p["state"]))
    script = "gauss/moire.mjs"
    data = json.dumps(dict(pupils=pupils,n=n,amp=amp,cycles=cycles)).encode()
    cmd = ["node","--permission", *["--allow-fs-read="+s for s in [script,*SOURCES[1:]]],script]
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,input=data))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--size",type=int,default=64)
    p.add_argument("--amp",type=float,default=.11)
    p.add_argument("--cycles",type=int,default=8)
    a = p.parse_args()
    print(json.dumps(sweep(a.size,a.amp,a.cycles)["report"],indent=2))
