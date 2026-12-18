"""Dreamscape's isolated Quill school. The planner sees completed failures only."""
import json
from pathlib import Path
from mendel import quill
from .dreamscape import put
from .hive_school import call, FIXED

PLAN = ["node", "--permission", "--allow-fs-read=pandora/hive_school.mjs",
        "--allow-fs-read=docs/recursive-hive", "pandora/hive_school.mjs", "guest"]
ROOM = ["node", "--permission", "--allow-fs-read=pandora", "--allow-fs-read=docs",
        "--allow-fs-read=volumes", "--allow-fs-read=autobrain/bodies", "--allow-fs-read=kraken", "--allow-fs-read=walk/web", "--allow-fs-read=water/web", "pandora/quill_school.mjs"]


def room(card, seed, mirror, links, rooms, train=False, blind=False, strong=False, restart=True):
    return call(ROOM, dict(card=quill.develop(card), seed=seed, mirror=mirror,
                           links=links, rooms=rooms, train=train, blind=blind, strong=strong, restart=restart))


def teach(card, mirror, adaptive, prior=None):
    history, lessons, links = [], [], prior or [0, 0]
    for index, fixed in enumerate(FIXED):
        plan = call(PLAN, history) if adaptive else dict(next=fixed)
        mask = plan["next"]
        result = room(card, (6021 if prior else 5121)+index, mirror, links, [mask], True, strong=bool(prior and mask&4))
        links = result["links"]
        history.append(dict(input=mask, observed=any(not r["pass"] for r in result["rows"])))
        lessons.append(dict(plan=plan, **result))
    return dict(links=links, lessons=lessons)


def study(card):
    schools = []
    for mirror in (0, 1):
        hive = teach(card, mirror, True)
        fixed = teach(card, mirror, False)
        links = hive["links"]
        reversal = teach(card, 1-mirror, True, links)
        tests = {}
        for arm, memory in (("hive", links), ("fixed", fixed["links"]),
                            ("naive", [0, 0]), ("blind", links), ("swap", links[::-1]),
                            ("relearn", reversal["links"])):
            target = 1-mirror if arm=="relearn" else mirror
            rows = []
            for seed in (7011, 7022, 7033):
                for strong in (False, True):
                    result = room(card, seed, target, memory, list(range(8)), blind=arm=="blind", strong=strong)
                    if result["links"] != memory:
                        raise ValueError("Evaluation changed the pupil")
                    rows.extend(dict(seed=seed, strong=strong, **r) for r in result["rows"])
            tests[arm] = dict(stay=sum(r["pass"] and not r["real"] for r in rows),
                              switch=sum(r["pass"] and r["real"] for r in rows),
                              rows=rows)
        schools.append(dict(mirror=mirror, hive=hive, fixed=fixed, reversal=reversal, tests=tests))
    return schools


def summary(data):
    return [dict(schedule=[r["plan"]["next"] for r in s["hive"]["lessons"]],
                 links=s["hive"]["links"],
                 scores={k:[v["stay"],v["switch"]] for k,v in s["tests"].items()})
            for s in data]


def grow(request, out):
    path = Path(out)
    path.mkdir(parents=True, exist_ok=False)
    put(path/"request.json", json.dumps(dict(operation="pandora/quill_school.py",request=request)))
    card = quill.school()
    put(path/"genome.json", json.dumps(card))
    data = study(card)
    put(path/"results.json", json.dumps(data))
    return summary(data)


def verify(folder):
    path = Path(folder)
    data = study(json.loads((path/"genome.json").read_bytes()))
    if data != json.loads((path/"results.json").read_bytes()):
        raise ValueError("Dreamscape replay diverged")
    return summary(data)
