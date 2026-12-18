"""An offline study of alternate routes into the same Pandora operation."""
import json
from pathlib import Path

from . import growth
from .cognition import challenge, grade, hive, learn
from .recovery import audit, project, remember, reopen, repair
from .self_study import PORTS, SOURCES, fields, laboratory, supplier

ROUTES = ("pair", "triple", "decoy", "single")
CHANGES = ["replace first", "replace second", "replace third", "uppercase", "space"]


def phrase(index, mask):
    words = SOURCES[index].split()
    for i in range(3):
        if mask & 1 << i:
            words[i] = "alt"+words[i]
    text = ("   " if mask & 16 else " ").join(words)
    return text.upper() if mask & 8 else text


def port(entries, name, index):
    if name in PORTS:
        return supplier(entries, name, index)
    if name not in ROUTES:
        raise ValueError("Unknown study")
    # Use distinct source prefixes so the four schools share no corrections.
    def query(mask):
        return "study"+name+" "+phrase(index, mask)
    growth.teach(entries, query(0), "pandora.learn")
    if name != "single":
        growth.teach(entries, query(7 if name == "triple" else 3),
                     "pandora.it" if name == "decoy" else "pandora.learn")

    def read(mask):
        answer, _ = growth.interact(entries, query(mask))
        return answer.startswith("pandora.learn |")
    return read


def school():
    result = {}
    with laboratory() as entries, hive() as ask:
        for name in ROUTES + PORTS:
            probe = port(entries, name, 0)
            first = learn(CHANGES if name in ROUTES else fields(name), probe, ask)
            old = challenge(first, probe)
            new = reopen(old, probe)
            reduced = reopen(old, probe, stress_ignored=False)
            budget = len(new["evidence"])
            ordered = project({x: probe(x) for x in range(budget)}, 32)
            result[name] = dict(old=old, new=new, reduced=reduced, ordered=ordered)
    return result


def test(studies, index):
    result = {}
    with laboratory() as entries:
        for name, trial in studies.items():
            probe = port(entries, name, index)
            truth = [probe(x) for x in range(32)]
            comparisons = {}
            for method, model in (("original", trial["old"]), ("revised", trial["new"]["model"]),
                                  ("ordered", trial["ordered"]), ("reduced", trial["reduced"]["model"])):
                scores = grade(model["forecast"], truth)
                comparisons[method] = dict(scores=scores, repairs=audit(model["forecast"], truth))
            revised = trial["new"]["model"]["forecast"]
            retry = []
            for x, actual in enumerate(truth):
                if not actual:
                    edit = repair(revised, x)
                    retry.append(dict(mask=x, edit=edit,
                                      worked=bool(edit) and probe(x ^ edit)))
            result[name] = dict(truth=truth, comparisons=comparisons, retry=retry)
    return result


def run(folder, verify=False):
    folder = Path(folder)
    path = folder / "recovery.json"
    if not verify:
        folder.mkdir(parents=True, exist_ok=False)
    studies = school()
    report = dict(studies=studies, exam=test(studies, 1))
    # A rare unobserved exception cannot be inferred just from coordinate compression.
    source = studies["single"]["new"]
    hidden = next(x for x in source["unseen"] if x & 7)
    truth = [v if i != hidden else not v for i, v in enumerate(report["exam"]["single"]["truth"])]
    revised = reopen(studies["single"]["old"], truth.__getitem__)
    if revised != source:
        raise ValueError("Hidden fixture leaked into training")
    rows = dict(source["evidence"])
    remember(rows, hidden, truth[hidden])
    report["limit"] = dict(mask=hidden, before=grade(source["model"]["forecast"], truth),
                           after=grade(project(rows, 32)["forecast"], truth))
    retest = dict(history=[dict(input=x, observed=y) for x, y in rows.items()],
                  forecast=source["model"]["forecast"], rule=studies["single"]["old"]["rule"])
    recovered = reopen(retest, truth.__getitem__)
    report["limit"]["reopened"] = recovered
    report["limit"]["final"] = grade(recovered["model"]["forecast"], truth)
    if verify:
        saved = json.loads(path.read_bytes())
        if saved != report or test(saved["studies"], 2) != saved["exam"]:
            raise ValueError("Replay or fresh vocabulary diverged")
    else:
        path.write_text(json.dumps(report, indent=1)+"\n", encoding="utf-8")
    for name, row in report["exam"].items():
        variants = row["comparisons"]
        print(name, "probes", len(studies[name]["new"]["evidence"]), "of 32",
              "correct", {k: v["scores"]["correct"] for k, v in variants.items()},
              "unneeded edits", [v["repairs"]["unnecessary"] for v in variants.values()])
    print("Hidden exception", hidden, "initial errors", report["limit"]["before"]["errors"],
          "answered after correction", report["limit"]["after"]["answered"],
          "extra probes", len(recovered["steps"]), "final", report["limit"]["final"])
    for row in report["exam"].values():
        revised = row["comparisons"]["revised"]
        if revised["repairs"]["minimal"] != 32 or not all(r["worked"] for r in row["retry"]):
            raise ValueError("A proposed repair failed verification")
    return report


def try_case(folder, name, mask):
    if name not in ROUTES + PORTS or not 0 <= mask < 32:
        raise ValueError("Choose a known port and a mask from 0 to 31")
    row = json.loads((Path(folder)/"recovery.json").read_bytes())["studies"][name]
    forecast = row["new"]["model"]["forecast"]
    if len(forecast) != 32 or any(type(v) is not bool for v in forecast):
        raise ValueError("Incomplete forecast")
    with laboratory() as entries:
        probe = port(entries, name, 2)
        actual = probe(mask)
        proposed = repair(forecast, mask)
        if actual != forecast[mask]:
            decision = "reopen"
        elif actual:
            decision = "preserve"
        elif proposed and probe(mask ^ proposed):
            decision = "restored in disposable copy"
        else:
            decision = "unresolved"
    record = dict(original=row["old"]["forecast"][mask], revised=forecast[mask],
                  observed=actual, decision=decision, undo=0 if actual else proposed if decision.startswith("restored") else None)
    print(json.dumps(record, indent=2))
    return record
