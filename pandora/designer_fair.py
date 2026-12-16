"""Hive 2.0 designers bred with a fairer judge (Hive 3.0 step one).

Same archived development worlds, designer grammar (mendel/designer.py), mutation law and
child budget as pandora/designer.py. Only the breeding judge changes: each designer raises
16 children per generation, rotating its design world through the batch, each judged on the
batch's other worlds. Exams: the archived fresh motion worlds and memory lives, every exam
fold measured with 8 proposal seeds. Evidence: choosing/README.md, LESSONS L225.
"""
import json
from pathlib import Path
from random import Random
import numpy as np
from mendel import designer as dna
from .designer import HOME, BALANCED, FLAT, read, school

GOAL = "Do your best to improve the hive"
SRC = HOME / "designers"
K = 16
SEEDS = 8
LINES = 32


def fitness(g, batch, line, t, k):
    return float(np.mean([school(g, batch[j % 4], np.delete(batch, j % 4, axis=0),
                                 5000 + 100 * line + t + (0 if j == 0 else 1000003 * j))["loss"] for j in range(k)]))


def breed(table, line, shuffle, k):
    r = Random(1700 + line)
    population = [dna.birth(r) for _ in range(16)]
    for t, batch in enumerate(table.reshape(8, 4, 6, 7, 3)):
        loss = [fitness(g, batch, line, t, k) for g in population]
        order = list(range(16))
        Random(9000 + 100 * line + t).shuffle(order)
        if not shuffle:
            order = list(range(16))
        ranks = sorted(range(16), key=lambda i: loss[order[i]])
        if t == 7:
            return population[ranks[0]]
        nxt = [population[i] for i in ranks[:2]]
        for _ in range(14):
            a, b = r.sample(ranks[:6], 2)
            nxt.append(dna.cross(population[a], population[b], r)[0])
        population = nxt


def exam(g, line, design, test):
    folds = [school(g, design[i], np.delete(test, i, axis=0), 12000 + 100 * line + i + 7919 * s)
             for i in range(len(design)) for s in range(SEEDS)]
    return np.array([f["components"] for f in folds]).mean(axis=0)


def run(folder, verify=False):
    def check(name, data):
        path = folder / (name + ".json")
        raw = json.dumps(data, allow_nan=False, sort_keys=True, indent=1)
        if verify:
            if json.loads(raw) != read(path):
                raise ValueError(path)
        else:
            path.write_text(raw)
    check("request", dict(request=GOAL, operation="pandora/designer_fair.py", children_per_designer=K,
                          exam_seeds=SEEDS, lines=LINES, source="frankenbolt-horizon/designers (archived tables)"))
    dev = np.array(read(SRC / "development.json"))
    ex = read(SRC / "exams.json")
    frozen = read(SRC / "frozen.json")
    groups = dict(published=[breed(dev, n, False, 1) for n in range(LINES)],
                  fair=[breed(dev, n, False, K) for n in range(LINES)],
                  fair_shuffled=[breed(dev, n, True, K) for n in range(LINES)],
                  balanced=[BALANCED] * LINES, uniform=[FLAT] * LINES)
    assert groups["published"][:8] == frozen["selected"], "published lineage must replay"
    check("frozen", groups)
    results = {}
    for task, design, test in (("motion", np.array(ex["physical"]), np.array(ex["physical"])),
                               ("memory", np.array(ex["memory"]), np.array(ex["changed"]))):
        per = {n: np.array([exam(g, line, design, test) for line, g in enumerate(gs)]).mean(axis=1)
               for n, gs in groups.items()}
        results[task] = {n: dict(loss=float(v.mean()), lines_better_than_published=int((v < per["published"] - 1e-12).sum()))
                         for n, v in per.items()}
    check("results", results)
    return dict(replayed=verify, results=results)


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    p = Path(folder)
    p.mkdir(parents=True, exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder), True)
