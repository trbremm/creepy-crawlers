"""Breed the hive's designers with a fairer judge (the breeder's equation applied to the breeders).

Same development worlds, grammar, mutation law and child budget as pandora/designer.py.
Only the breeding judge changes: each designer raises k children per generation,
rotating its design world through the batch, each judged on the batch's other worlds.
k = 1 reproduces the published lineage exactly.

python choosing/hive.py            -> choosing/hive.json (published 8-line exam + 32 lines with an 8-seed exam)
python choosing/hive.py --verify   -> recompute and compare
"""
import json
import sys
from pathlib import Path
from random import Random
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mendel import designer as dna  # noqa: E402
from pandora.designer import school, BALANCED, FLAT  # noqa: E402

HOME = Path(__file__).resolve().parents[1]
H = HOME / "frankenbolt-horizon/designers"
OUT = HOME / "choosing/hive.json"
KS = (1, 4, 16)


def fitness(g, batch, line, t, k):
    losses = []
    for j in range(k):
        f = j % 4
        seed = 5000 + 100 * line + t + (0 if j == 0 else 1000003 * j)
        losses.append(school(g, batch[f], np.delete(batch, f, axis=0), seed)["loss"])
    return float(np.mean(losses))


def breed(table, line, shuffle, k):
    r = Random(1700 + line)
    population = [dna.birth(r) for _ in range(16)]
    genes = []
    for t, batch in enumerate(table.reshape(8, 4, 6, 7, 3)):
        loss = [fitness(g, batch, line, t, k) for g in population]
        order = list(range(16))
        Random(9000 + 100 * line + t).shuffle(order)
        if not shuffle:
            order = list(range(16))
        ranks = sorted(range(16), key=lambda i: loss[order[i]])
        genes.append({key: float(np.mean([g[key] for g in population])) for key in dna.DOMAINS})
        if t == 7:
            break
        nxt = [population[i] for i in ranks[:2]]
        for _ in range(14):
            a, b = r.sample(ranks[:6], 2)
            nxt.append(dna.cross(population[a], population[b], r)[0])
        population = nxt
    return population[ranks[0]], genes


def exam(g, line, design, test, seeds=1):
    """seeds=1 is the published exam; more seeds only sharpen the measurement of a frozen designer."""
    folds = [school(g, design[i], np.delete(test, i, axis=0), 12000 + 100 * line + i + 7919 * s)
             for i in range(len(design)) for s in range(seeds)]
    return np.array([f["components"] for f in folds]).mean(axis=0)


def run(lines=8, seeds=1, check=True):
    dev = np.array(json.loads((H / "development.json").read_bytes()))
    ex = json.loads((H / "exams.json").read_bytes())
    tasks = dict(motion=(np.array(ex["physical"]),) * 2,
                 memory=(np.array(ex["memory"]), np.array(ex["changed"])))
    frozen = json.loads((H / "frozen.json").read_bytes())
    groups, drift = {}, {}
    for k in KS:
        for shuffle in (False, True):
            name = f"{'shuffled' if shuffle else 'evolved'}_k{k}"
            out = [breed(dev, line, shuffle, k) for line in range(lines)]
            groups[name] = [w for w, _ in out]
            drift[name] = [d for _, d in out]
    if check:
        assert groups["evolved_k1"][:8] == frozen["selected"] and groups["shuffled_k1"][:8] == frozen["shuffled"]
    groups["balanced"] = [BALANCED] * lines
    groups["uniform"] = [FLAT] * lines
    res = {}
    for task, (design, test) in tasks.items():
        per = {n: np.array([exam(g, line, design, test, seeds) for line, g in enumerate(gs)]) for n, gs in groups.items()}
        base = per["evolved_k1"].mean(axis=1)
        res[task] = {n: dict(loss=float(v.mean()), components=v.mean(axis=0).tolist(),
                             lines_better_than_k1=int((v.mean(axis=1) < base - 1e-12).sum()),
                             per_line=v.mean(axis=1).tolist()) for n, v in per.items()}
    return dict(results=res, winners=groups, mean_genes_by_generation=drift)


def both():
    return dict(published=run(), sharp=run(lines=32, seeds=8))


if __name__ == "__main__":
    res = json.loads(json.dumps(both()))
    if "--verify" in sys.argv:
        if res != json.loads(OUT.read_bytes()):
            raise SystemExit("hive: results differ")
        print("hive: replay exact")
    else:
        OUT.write_text(json.dumps(res, indent=1))
        for part in res:
            for task, r in res[part]["results"].items():
                for n, v in r.items():
                    print(part, task, n, "%.6f" % v["loss"], v["lines_better_than_k1"])
