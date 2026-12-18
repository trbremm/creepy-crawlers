"""Dreamscape schooling and paired futures with no live planner."""
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from mendel import quill
from .dreamscape import put
from .quill_school import PLAN, ROOM, call

WORKER = [*ROOM[:-1], "pandora/quill_anticipation.mjs"]
FUTURES = [(8101, 0), (8112, 3), (8123, 5), (8134, 7)]


def school(card, mirror):
    weights = [0, 0]
    history, lessons = [], []
    for i in range(6):
        choice = call(PLAN, history)
        mask = choice["next"]
        result = call(WORKER, dict(card=card, mirror=mirror, weights=weights,
                                   seed=6301+i, mask=mask, practice=True))
        history.append(dict(input=mask, observed=any(not r["pass"] for r in result["lessons"])))
        weights = result["weights"]
        lessons.append(dict(choice=choice, **result))
    tests = [call(WORKER, dict(card=card, mirror=mirror, weights=weights,
                               seed=seed, mask=mask, practice=False)) for seed, mask in FUTURES]
    return dict(mirror=mirror, lessons=lessons, weights=weights, tests=tests)


def study(card):
    checked = quill.validate_anticipation(card)
    with ThreadPoolExecutor(2) as pool:
        return list(pool.map(lambda i: school(checked, i), (0, 1)))


def summary(data):
    counts = {}
    for arm in data[0]["tests"][0]:
        rows = [r for s in data for test in s["tests"] for r in test[arm]]
        counts[arm] = [sum(r["pass"] and r["rise"] for r in rows),
                       sum(r["pass"] and not r["rise"] for r in rows),
                       sum(r["meal"] is not None and r["meal"]<68 for r in rows),
                       sum(r["meal"] is not None and r["actions"][-1][1]=="warm" for r in rows)]
    return dict(columns=["prepare", "stay", "feedBy67", "warmAt119AfterMeal"], counts=counts)


def grow(request, out):
    path = Path(out)
    path.mkdir(parents=True, exist_ok=False)
    put(path/"request.json", json.dumps(dict(request=request, operation="pandora/quill_anticipation.py")))
    card = quill.anticipation()
    put(path/"genome.json", json.dumps(card))
    data = study(card)
    put(path/"results.json", json.dumps(data))
    return summary(data)


def verify(folder):
    path = Path(folder)
    data = study(json.loads((path/"genome.json").read_bytes()))
    if data != json.loads((path/"results.json").read_bytes()):
        raise ValueError("Anticipation replay diverged")
    return summary(data)
