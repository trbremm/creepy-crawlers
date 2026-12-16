"""Matched straight-strip controls for the load paid during a held commitment."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from .pain import GOAL, run, save

REQUEST = dict(request=GOAL,operation="pandora/pain_load.py",worlds=["strain","sham"])


def study(path, verify):
    def one(name):
        folder = path/name
        if not verify:
            folder.mkdir()
        result = run(folder,verify,name)
        return dict(restarts=result["restarts"],final=result["scores"]["RG"][-1])
    with ThreadPoolExecutor(2) as pool:
        return dict(zip(REQUEST["worlds"],pool.map(one,REQUEST["worlds"])))


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    save(p/"request.json",REQUEST)
    return study(p,False)


def verify(folder):
    path = Path(folder)
    record = json.loads((path/"request.json").read_bytes())
    if record.get("world") in REQUEST["worlds"]:
        return run(path,True,record["world"])
    if record != REQUEST:
        raise ValueError(record)
    return study(path,True)
