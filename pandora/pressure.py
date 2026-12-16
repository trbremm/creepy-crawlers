"""Offline test of a local developmental signal. Simulation only."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .shadow import ROOT, dna, digest, save

GOAL="Let's find a mechanism to trigger growth. Look back at all the theories we explored today"
OP="pandora/pressure.py"


def batch(board,seeds):
    result=json.loads(subprocess.run(["node","--permission","--allow-fs-read=docs/frankenbolt",
        "--allow-fs-read=docs/sphero","--allow-fs-read=pandora/pressure.mjs","pandora/pressure.mjs"],
        cwd=ROOT,check=True,input=json.dumps(dict(board=board,seeds=seeds)).encode(),
        stdout=subprocess.PIPE).stdout)
    return result


def run(seeds):
    board=dna.grow(dna.write())
    with ThreadPoolExecutor(max_workers=4) as pool:
        batches=list(pool.map(lambda group: batch(board,group),
                              [seeds[i:i+4] for i in range(0,len(seeds),4)]))
    summary={}
    for key in batches[0]["summary"]:
        summary[key]={name:sum(b["summary"][key][name]*(len(b["rows"])/len(b["summary"])/len(seeds)
                         if name=="mean_mm" else 1) for b in batches) for name in batches[0]["summary"][key]}
    return dict(anatomy=digest(board),summary=summary,
                attempts=sum(b["attempts"] for b in batches),rows=[r for b in batches for r in b["rows"]])


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/"request.json",dict(request=request,operation=OP,hardware=False,
        mechanism="local split versus pooled prediction of later modulation"))
    result=run(list(range(901,917)))
    save(path/"evidence.json",result)
    return result["summary"]


def verify(folder):
    if run(list(range(901,917)))!=json.loads((Path(folder)/"evidence.json").read_bytes()):
        raise ValueError("Different growth decisions")
    return dict(reproduced=True)
