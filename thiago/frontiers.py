"""Synthetic-only challenge suite. The output proposes tests, never actions."""
from collections import Counter
import json
from random import Random

from oppenheimer.thiago import CounterModel, evaluate
from . import ACTIONS, Companion
from .bench import Recent, score
from .retention import Adaptive

SEEDS = (901, 907, 911, 919, 929)
MODELS = dict(pilot=Companion, pooled=lambda: CounterModel(True), count=CounterModel,
              recent=Recent, erase=lambda: Adaptive("erase"), rotate=lambda: Adaptive("rotate"),
              noRhythm=lambda: Adaptive(rhythm=False), adaptive=Adaptive)
QUESTIONS = {
    "scattered": "Does one unusual tool selection disturb the next ordinary selection?",
    "run": "How many repeated corrections justify changing a tool hint?",
    "return": "Can a suspended supplier regain its old hint after a restart?",
    "expired": "Should an older route survive a long period of contrary evidence?",
    "falseReturn": "Can a single old selection revive a stale tool hint?",
    "periodic": "Can Pandora anticipate a recurring diagnostic step after one skipped visit?",
    "shuffled": "Does the same cadence detector invent a pattern under shuffled timing?",
    "menu": "Can partial menu overlap transfer evidence without learning from a missing tool?",
    "noise": "Should the threshold for changing hints depend on observed inconsistency?",
    "rare": "Does unrelated activity displace the route of a rarely used tool?",
}


def stream(seed, case):
    rng = Random(seed)
    a, b, c, d = rng.sample(ACTIONS, 4)
    exceptions = [i for i in range(1, 41) if i % 5 == 0 and i != 30]
    if case == "shuffled":
        exceptions = rng.sample(range(1, 41), len(exceptions))
    for t in range(1, 61):
        ctx, options, choice, phase = "main", ACTIONS, a, "stable"
        if case in ("scattered", "run"):
            if t in ([13, 18, 23, 28, 33, 38] if case == "scattered" else range(13, 19)):
                choice, phase = b, "exception"
        elif case in ("return", "expired", "falseReturn"):
            end = 32 if case == "expired" else 18
            if 12 < t <= end or (case == "falseReturn" and t > end+1):
                choice, phase = b, "changed"
            if t == end+2:
                phase = "afterReturn"
        elif case in ("periodic", "shuffled"):
            if t in exceptions:
                choice, phase = b, "exception"
            if t > 40:
                choice, phase = c, "changed"
        elif case == "menu":
            if 12 < t <= 25:
                options, choice, phase = (b, c, d), b, "restricted"
            elif 25 < t <= 31:
                options, phase = (a, c, d), "newMenu"
            elif t == 32:
                phase = "restored"
        elif case == "noise":
            if rng.random() < .2:
                choice, phase = rng.choice([b, c, d]), "exception"
        elif case == "rare":
            if 4 < t < 58:
                ctx, choice = "neighbor", c if t < 30 else d
            if t == 58:
                phase = "restored"
        else:
            raise ValueError(case)
        yield ctx, tuple(rng.sample(options, len(options))), choice, phase


def trial(factory, events):
    model = factory()
    stats = Counter(total=0, correct=0, answered=0, wrong=0, abstained=0)
    peak = 0
    for context, menu, choice, phase in events:
        guess = model.predict(context, menu)
        if guess != model.predict(context, menu[::-1]) or (guess and guess not in menu):
            raise ValueError("Menu invariance or membership failed")
        stats["total"] += 1
        stats["answered"] += guess is not None
        stats["correct"] += guess == choice
        stats["wrong"] += guess is not None and guess != choice
        stats["abstained"] += guess is None
        stats[phase+"Total"] += 1
        stats[phase+"Correct"] += guess == choice
        stats[phase+"Wrong"] += guess is not None and guess != choice
        if isinstance(model, Adaptive):
            model.observe(context, choice, menu)
            peak = max(peak, model.explain(context, menu)["active"])
        else:
            model.observe(context, choice)
    return dict(stats, peak=peak)


def summarize(rows):
    keys = rows[0].keys()
    return {k: (max if k == "peak" else sum)(r[k] for r in rows) for k in keys}


def rank(scores):
    ranked = []
    for case, rows in scores.items():
        # The run is also the equal-exposure partner for scattered.
        if case == "run":
            continue
        best = max(("pilot", "pooled", "count", "recent", "erase", "noRhythm"),
                   key=lambda k: rows[k]["correct"])
        delta = rows[best]["correct"] - rows["adaptive"]["correct"]
        if delta > 0:
            ranked.append(dict(case=case, lost=delta, comparator=best,
                               question=QUESTIONS[case]))
    return sorted(ranked, key=lambda item: (-item["lost"], item["case"]))


def report():
    runs = {case: {k: [trial(f, stream(seed, case)) for seed in SEEDS]
                   for k, f in MODELS.items()} for case in QUESTIONS}
    scores = {case: {k: summarize(rows) for k, rows in models.items()}
              for case, models in runs.items()}
    regression = {k: [score(f, False), score(f, True)] for k, f in MODELS.items()}
    return dict(scope="invented choices only", seeds=list(SEEDS), kit=evaluate(Adaptive),
                regression811=regression,
                scores=scores, frontiers=rank(scores),
                bySeed={case: {k: [r["correct"] for r in rows] for k, rows in m.items()}
                        for case, m in runs.items()})


if __name__ == "__main__":
    print(json.dumps(report(), indent=1))
