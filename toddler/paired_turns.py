"""Cross the two reversed-turn probes without treating a prediction as evidence."""
from collections import Counter
import json
from pathlib import Path
import subprocess

from insight.questions import WORKER
from . import ask
from .replay import archive, features

ROOT = Path(__file__).resolve().parents[1]


def plan(events, picks):
    cases = [{"when": features(e), "answer": str(p)}
             for e, p in zip(events, picks, strict=True)]
    proposal = ask({"target": "endpoint", "cases": cases})
    fields = ("start", "direction")
    tables = [{c["when"][f]: c["answer"] for c in cases} for f in fields]
    reverse = [features(e, -1) for e in events]
    first = reverse.index(proposal["probe"])
    # The worker sees only partitions of predictions. Two familiar
    # inputs are included as controls alongside both disputed turns.
    matrix = []
    for query in [c["when"] for c in cases] + reverse:
        a, b = [t[query[f]] for f, t in zip(fields, tables)]
        matrix.append([[0], [int(a != b)]])
    return first, matrix


def compare():
    plans = []
    for seed in (11, 29, 47):
        birth = archive("results", seed)
        events = birth["exam"]
        for twin, world in birth["worlds"].items():
            for cue in sorted({e["cue"] for e in events}):
                ids = [i for i, e in enumerate(events) if e["cue"] == cue]
                first, matrix = plan([events[i] for i in ids],
                                     [world["arms"]["intact"]["picks"][i] for i in ids])
                plans.append((seed, twin, ids[first], ids[1-first], matrix))
    # With two hypotheses every row can be ranked together.
    rows = [row for *_, matrix in plans for row in matrix]
    vote = json.loads(subprocess.check_output(
        ["node", "--permission", "--allow-fs-read="+WORKER, WORKER], cwd=ROOT,
        input=json.dumps(rows).encode(), timeout=15))
    if vote["choices"] != [i for i in range(len(rows)) if i % 4 >= 2]:
        raise ValueError("Anonymous selector disagreed on a reversed or familiar cue")

    births = {s: archive("results", s) for s in (11, 29, 47)}
    nights = {s: archive("night", s) for s in births}
    totals = {}
    for seed, twin, i, j, _ in plans:
        truth = births[seed]["worlds"][twin]["truth"]
        if truth[i] == truth[j]:
            raise ValueError("The paired targets must differ")
        for arm, trial in nights[seed]["worlds"][twin].items():
            score = totals.setdefault(arm, Counter())
            a, b = [trial["reverse"]["rows"][k]["pick"] for k in (i, j)]
            score["both_tied"] += a is None and b is None
            score["first_correct"] += a == truth[i]
            score["second_correct"] += b == truth[j]
            score["same_choice"] += a is not None and a == b
            score["both_correct"] += a == truth[i] and b == truth[j]
    return dict(pairs=len(plans), selected=len(vote["choices"]), arms=totals)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
