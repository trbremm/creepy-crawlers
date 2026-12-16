"""Offline test of feedback, local buckling and recoverability."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from .shadow import ROOT, dna, digest, save

OP="pandora/critical.py"
GOAL="Run it"


def execute(payload):
    return json.loads(subprocess.check_output(
        ["node","--permission","--allow-fs-read=docs/frankenbolt","--allow-fs-read=docs/sphero",
         "--allow-fs-read=pandora/critical.mjs","pandora/critical.mjs"],
        cwd=ROOT,input=json.dumps(payload,allow_nan=False).encode()))


def build():
    board=dna.grow(dna.write())
    with ThreadPoolExecutor(max_workers=4) as pool:
        batches=list(pool.map(lambda i:execute(dict(board=board,seeds=list(range(i,i+4)))),
                              range(1001,1017,4)))
    result=batches[0].copy()
    result["rows"]=[r for b in batches for r in b["rows"]]
    result["attempts"]=sum(b["attempts"] for b in batches)
    for gain,item in result["summary"].items():
        for key in item:
            total=sum(b["summary"][gain][key] for b in batches)
            item[key]=total if key in ("native","local","fixed","uniform","shuffled") else total/len(batches)
    resumed=execute(dict(board=board,restart=result["checkpoint"]))
    if resumed!=result["continuation"]:
        raise ValueError("Material restart mismatch")
    result["anatomy"]=digest(board)
    return result


def grow(request, folder):
    if request!=GOAL:
        raise ValueError("Use the agreed criticality experiment")
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/"request.json",dict(operation=OP,request=request,hardware=False,
        scope="Remove growth triggers. Test whether sustained local instability reorganises tissue and restores distinctions."))
    result=build()
    save(path/"evidence.json",result)
    return result["summary"]


def verify(folder):
    if build()!=json.loads((Path(folder)/"evidence.json").read_bytes()):
        raise ValueError("Different criticality run")
    return dict(reproduced=True)
