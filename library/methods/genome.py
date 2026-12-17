"""Synthesize and replay scalar error measures over paired traces."""
from itertools import product
import json
import math
from pathlib import Path
import random
import statistics

SHELF = Path(__file__).with_name("genomes")
VERSION = "paired-errors-v1"
TARGETS = {
    "rmse": "Root mean square error of observed versus expected.",
    "bias": "Signed mean error, observed minus expected.",
    "spread": "Population standard deviation of signed errors.",
}
STAGES = (("raw", "center"), ("signed", "absolute", "square"),
          ("mean", "max", "sum"), ("identity", "sqrt"))
TRAIN = [[(0., 2.)], [(2., -1.), (1., 5.)], [(1., 1.), (3., 1.), (5., 4.)]]


def errors(rows):
    return [y-x for x, y in rows]


def run(recipe, rows):
    center, transform, reduce, finish = recipe
    values = errors(rows)
    if center == "center":
        # Shift first so constant decimal offsets center to exactly zero.
        origin = values[0]
        values = [x-origin for x in values]
        mean = statistics.fmean(values)
        values = [x-mean for x in values]
    if transform == "square":
        values = [x*x for x in values]
    elif transform == "absolute":
        values = list(map(abs, values))
    value = {"mean": statistics.fmean, "max": max, "sum": math.fsum}[reduce](values)
    return math.sqrt(value) if finish == "sqrt" else value


def reference(name, rows):
    if name == "rmse":
        return math.dist(*zip(*rows))/math.sqrt(len(rows))
    diffs = [b-a for a, b in rows]
    if name == "bias":
        return statistics.mean(diffs)
    return statistics.pstdev(diffs)


def holdout():
    rng = random.Random(849)
    yield [(3., 3.)]
    yield [(0., .1)] * 3
    yield [(1., 4.), (-5., -2.)]
    for n in (2, 3, 8, 41):
        for scale in (1e-8, 1., 1e8):
            rows = [(rng.uniform(-scale, scale), rng.uniform(-scale, scale)) for _ in range(n)]
            yield rows
            yield [(y, x) for x, y in rows]


def matches(name, recipe, cases):
    try:
        return all(math.isclose(run(recipe, rows), reference(name, rows),
                                rel_tol=1e-12, abs_tol=1e-20) for rows in cases)
    except ValueError:
        return False


def verify(name, gene, ask=None, *, report=False):
    if (name not in TARGETS or not isinstance(gene, dict)
            or set(gene) != {"version", "name", "proposal", "recipe"}
            or gene["version"] != VERSION or gene["name"] != name):
        raise ValueError("Invalid method identity")
    for key in ("proposal", "recipe"):
        seq = gene[key]
        if not isinstance(seq, list) or len(seq) != len(STAGES) or any(
                token not in options for token, options in zip(seq, STAGES)):
            raise ValueError("Invalid method instruction")
    if not matches(name, gene["recipe"], TRAIN) or not matches(name, gene["recipe"], holdout()):
        raise ValueError("Method failed replay")
    from . import verification
    verifier = verification.check(name, gene["recipe"], ask, adversaries=report == "adversaries")
    return verifier if report else gene


def grow(name, ask):
    grammar = "root ::= " + ' " " '.join(
        "(" + " | ".join(map(json.dumps, stage)) + ")" for stage in STAGES)
    proposal = ask("Design a numerical pipeline on observed minus expected errors. "
                   "Choose raw or center (subtract mean), signed or absolute or square, "
                   "mean or max or sum, identity or sqrt. Return four space-separated words.",
                   TARGETS[name], 24, grammar=grammar).strip().split()
    if tuple(proposal) not in product(*STAGES):
        raise ValueError("Invalid hive recipe")
    for recipe in [proposal, *map(list, product(*STAGES))]:
        if matches(name, recipe, TRAIN):
            return verify(name, dict(name=name, version=VERSION, proposal=proposal, recipe=recipe), ask)
    raise ValueError("No matching method")


def path_for(name):
    if name not in TARGETS:
        raise ValueError("No trusted reference for this method")
    path = SHELF / (name + ".json")
    if SHELF.is_symlink() or path.is_symlink():
        raise ValueError("Redirected method shelf")
    return path


def load(name, ask=None, *, report=False):
    return verify(name, json.loads(path_for(name).read_text(encoding="utf8")), ask, report=report)


def replay(ask=None, *, report=False):
    results = {}
    for path in sorted(SHELF.glob("*.json")):
        checked = load(path.stem, ask, report=report)
        results[path.stem] = checked if report else checked["recipe"]
    return results


def evaluate(name, rows, ask):
    path = path_for(name)
    cold = not path.exists()
    if cold and not ask:
        raise ValueError("Missing method. Repeat with --grow")
    gene = grow(name, ask) if cold else load(name, ask)
    value = run(gene["recipe"], rows)
    if not math.isclose(value, reference(name, rows), rel_tol=1e-12, abs_tol=1e-20):
        raise ValueError("Method disagrees with reference on supplied rows")
    if cold:
        SHELF.mkdir(exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(gene, out, indent=2)
            out.write("\n")
    return dict(value=value, recipe=gene["recipe"], proposal=gene["proposal"])
