"""Offline forks. The hive receives only a completed class failure flag."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from mendel import quill
from .quill_school import PLAN, ROOM, call
from .dreamscape import put

WORKER = [*ROOM[:-1], "pandora/quill_fork.mjs"]
PRIOR = Path(__file__).resolve().parents[1]/"log/2026-12-18/1934-quill-results.json"


def school(pair, delayed=True):
    field, mirror = pair
    card = quill.grow_fork(quill.fork(field, delayed))
    history, lessons, saved = [], [], None
    for block in range(6):
        choice = call(PLAN, history)
        mask = choice["next"]
        result = call(WORKER, dict(card=card, seed=field*113, saved=saved, mirror=mirror,
                                   mask=mask, block=block))
        saved = result["saved"]
        lessons.append([mask, result["failures"]])
        history.append(dict(input=mask, observed=result["failures"]>400))
    prior = json.loads(PRIOR.read_bytes())
    if prior["card"] != card["parent"]:
        raise ValueError("Wrong gland lineage")
    result = call(WORKER, dict(card=card, seed=9871, saved=saved, mirror=mirror,
                               mask=7, trial=True, contacts=prior["pupils"][0]["weights"]))
    return dict(field=field, mirror=mirror, lessons=lessons, saved=saved, **result)


def study(delayed=True):
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(lambda pair: school(pair,delayed), [(f,m) for f in (1,2,3) for m in (0,1)]))


def summary(rows):
    return [[r["field"],r["mirror"],r["alert"],[a["meals"] for a in r["scores"].values()]]
            for r in rows]


def grow(request,out):
    path=Path(out)
    path.mkdir(parents=True,exist_ok=False)
    put(path/"request.json",json.dumps(dict(request=request,operation="pandora/quill_fork.py")))
    rows=study()
    put(path/"results.json",json.dumps(rows))
    return summary(rows)


def verify(folder):
    data=study()
    if data!=json.loads((Path(folder)/"results.json").read_bytes()):
        raise ValueError("Fork replay changed")
    return summary(data)
