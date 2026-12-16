"""Pandora's first-molt school. Continue verified phase-one tissue in a fresh arena."""
import json
import subprocess
from pathlib import Path
from .shadow import ROOT, dna, digest, save

GOAL = "Let strained tissue grow a new structure while preserving his learned history"
OP = "pandora/molt.py"


def birth():
    evidence = json.loads((ROOT/"shadow-school/evidence.json").read_bytes())
    board = dna.grow(dna.write())
    if digest(board) != evidence["lineage"][0]["anatomy"]:
        raise ValueError("Different inherited anatomy")
    parents = {name:evidence["checkpoint"]["0.9-"+name] for name in ("paired","independent")}
    return dict(board=board, parents=parents)


def execute(data):
    return json.loads(subprocess.run(["node","--permission","--allow-fs-read=docs/frankenbolt",
        "--allow-fs-read=docs/sphero","--allow-fs-read=pandora/molt.mjs","pandora/molt.mjs"],
        cwd=ROOT, check=True, input=json.dumps(data,allow_nan=False).encode(),capture_output=False,
        stdout=subprocess.PIPE).stdout)


def build():
    source = birth()
    result = execute(source)
    if execute(dict(board=source["board"],resume=result["checkpoints"]["paired"])) != result["restart"]:
        raise ValueError("Different restart")
    result["source"] = digest(source)
    result["pending"] = ["independent developmental law", "selective shadow avoidance"]
    return result


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/"request.json",dict(operation=OP,request=request,phase="Phase two, first molting",
         runtime="one local triangle on saturation",supplier="Mendel Frankenbolt v1",hardware=False))
    result=build()
    save(path/"evidence.json",result)
    return result["scores"]


def verify(folder):
    if build()!=json.loads((Path(folder)/"evidence.json").read_bytes()):
        raise ValueError("Different molt")
    return dict(reproduced=True)


if __name__ == "__main__":
    from .shadow_page import package
    package("molt",birth(),["molt.mjs","molt-ui.mjs"])
