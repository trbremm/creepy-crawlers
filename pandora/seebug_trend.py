"""Pandora school of memory direction. Paired rewards supply every action value."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from .seebug_learned import school, pupil, practice, train, targets, worker, walk, grade, challenge
from .bug_consequence import LAB
from .seebug_recovery import calibrate, dna
from .retrofit import direction_control as reindex

ROOT = LAB.parent/"seebug-trend"
PRIOR = LAB.parent/"seebug-learned/context"


def teach(transitions=False):
    with ThreadPoolExecutor(max_workers=3) as pool:
        design = (((96, None, 4000), (48, 1.4, 5000), (48, 3, 6000)) if transitions else
                  ((384, None, 0), (96, 1.4, 1000), (96, 3, 2000)))
        parts = [pool.submit(school, n, "trend", norm, offset, transitions=transitions)
                 for n, norm, offset in design]
        laws = [part.result()["law"] for part in parts]
    # The independent rehearsals use disjoint strength bands. No decisions
    # depend on the accumulated totals until the school is frozen.
    law = dict(laws[0])
    for key in ("gain", "samples"):
        law[key] = [sum(items) for items in zip(*(part[key] for part in laws), strict=True)]
    original = json.loads((PRIOR/"release.json").read_bytes())["law"]
    if not transitions and reindex(law, "pooled") != original:
        raise ValueError("the school did not preserve the original matched returns")
    return law


CASES = {"weak": (11, 4911, None), "healthy": (29, 32504, None),
         "earlier": (11, 33293, 611), "reserved": (29, 33401, 433)}


def start(seed, law, arm):
    if arm == "fixed":
        return pupil(seed, law, "fixed")
    return pupil(seed, reindex(law, arm), "learned",
                 "confidence" if arm == "pooled" else "trend")


def favors(state, index):
    cost = state["gene"]["regulation_school"].get("cost", 0)
    return state["law"]["gain"][index] > cost*state["law"]["samples"][index]


def trace(state, rows, switch):
    events, mask, rewards = [], [], []
    counts = {s: [0, 0, 0, 0] for s in ("improving", "flat", "deteriorating")}
    contrast = None
    with worker(state) as c:
        for i, (stream, cue) in enumerate(rows):
            reverse = switch is None or i < switch
            answer = c(practice=stream, cue=cue)
            bit = int(answer == targets(stream, cue, reverse)[0])
            event = c(bit=bit)
            rewards.append(bit)
            active = event["active"]
            mask.append(active)
            change = active != event["before"]
            if change:
                events.append(dict(index=i, cue=cue, **event))
            if event.get("group") is not None:
                d = event["delta"]
                key = "improving" if d < 0 else "deteriorating" if d > 0 else "flat"
                bucket = counts[key]
                bucket[0] += 1
                bucket[1] += int(active)
                bucket[2] += int(change and active)
                bucket[3] += int(change and not active)
                other = 6*event["group"]+2-event["bin"]
                if contrast is None and favors(state, other) != active:
                    contrast = i
        return c(save=True), events, mask, rewards, counts, contrast


def isolate(state, rows, switch, i):
    # Replay the same prefix. Replace only the sign used for this decision.
    prior = train(state, rows[:i], switch)[0]
    opposite = dict(prior, law=reindex(prior["law"], "reverse"))
    def one(checkpoint):
        stream, cue = rows[i]
        with worker(checkpoint) as c:
            response = c(practice=stream, cue=cue)
            bit = int(response == targets(stream, cue, switch is None or i < switch)[0])
            return response, c(bit=bit), c(save=True)
    a, left, end = one(prior)
    b, right, twin = one(opposite)
    if a != b or left["active"] == right["active"] or left["size"] != right["size"]:
        raise ValueError("direction comparison does not isolate a decision")
    if end["randomState"] != twin["randomState"] or end["law"]["recent"] != twin["law"]["recent"]:
        raise ValueError("different trials")
    k = left["k"]
    return dict(index=i, cue=rows[i][1], same_reply=a, history=end["law"]["recent"][k],
                normal=left, reversed=right, gains=prior["law"]["gain"][3*left["group"]:3*left["group"]+3])


def trial(job):
    name, cfg, arm, law, *priced = job
    seed, stream, switch = cfg
    rows = list(practice(stream, 2048))
    state = start(seed, law, arm)
    if priced and priced[0] and arm != "fixed":
        state["gene"] = dna.learned(seed, context="confidence" if arm == "pooled" else "trend", priced=True)
    end, changes, mask, rewards, counts, contrast = trace(state, rows, switch)
    reverse = switch is None
    report = dict(rewards=sum(rewards), caps=sum(mask), changes=len(changes),
                  first=changes[:2], prior=grade(end, challenge(32502, 21), reverse),
                  unseen=grade(end, challenge(33278, 27), reverse),
                  active=[r["active"] for r in end["regulators"]] if arm == "fixed"
                  else end["law"]["active"])
    if arm == "trend":
        report["directions"] = counts
        report["walk"] = walk(end, seed, reverse)
        if contrast is not None:
            report["isolated"] = isolate(state, rows, switch, contrast)
        if name == "weak":
            cut = mask.index(True)+1 if any(mask) else 1024
            half = train(state, rows[:cut])[0]
            if train(half, rows[cut:])[0] != end:
                raise ValueError("cold replay diverged")
            report["restart"] = cut
    return name, arm, report, end


def compare(law, transitions=False):
    cases = dict(CASES, test=(29, 33402, 737)) if transitions else CASES
    gauge = calibrate()
    results = {name: {} for name in cases}
    states = {}
    jobs = [(name, cfg, arm, gauge if arm == "fixed" else law)
            for name, cfg in cases.items() for arm in ("trend", "pooled", "reverse", "fixed")]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name, arm, report, end in pool.map(trial, jobs):
            results[name][arm] = report
            if arm == "trend":
                states[name] = end
    for name in (() if transitions else ("weak", "healthy")):
        previous = json.loads((PRIOR/"release.json").read_bytes())["cases"][name]["learned"]
        if any(previous[key] != value for key, value in results[name]["pooled"].items()):
            raise ValueError("pooled arm changed")
    return dict(states, comparison=results, law=law)


def summary(results):
    return {n: {a: [sum(r["prior"]), sum(r["unseen"]), r["changes"], r["caps"], r["rewards"]]
                for a, r in arms.items()} for n, arms in results["comparison"].items()}


def grow(request, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    results = compare(teach())
    records = dict(results, request=dict(request=request, operation="pandora/seebug_trend.py",
                                         body="Seebug", source="d675caa3"))
    for name, value in records.items():
        (out/f"{name}.json").write_text(json.dumps(value, indent=2, allow_nan=False)+"\n",
                                       encoding="utf-8")
    return summary(results)


def verify(folder):
    results = compare(teach())
    for name, value in results.items():
        if json.loads((Path(folder)/f"{name}.json").read_bytes()) != value:
            raise ValueError(f"{name} diverged")
    return summary(results)


def transition_school(folder=ROOT):
    destination = Path(folder)/"transitions"
    destination.mkdir(exist_ok=True)
    law = teach(True)
    print(law, flush=True)
    results = compare(law, True)
    for name, value in results.items():
        path = destination/f"{name}.json"
        if path.exists():
            if json.loads(path.read_bytes()) != value:
                raise ValueError(f"{name} diverged")
        else:
            with path.open("x", encoding="utf8") as f:
                json.dump(value, f, indent=2, allow_nan=False)
                f.write("\n")
    print(summary(results))


def inspect(folder):
    records = json.loads((folder/"comparison.json").read_bytes())
    print("case        arm       recall /96   depth27   changes   capped   reward /2048")
    for case, arms in records.items():
        for arm, r in arms.items():
            print(f"{case:11} {arm:9} {sum(r['prior']):10} {sum(r['unseen']):9} "
                  f"{r['changes']:9} {r['caps']:8} {r['rewards']:10}")
        if "isolated" in arms["trend"]:
            fork = arms["trend"]["isolated"]
            print("  cue", fork["cue"], "question", fork["index"]+1,
                  "weighted misses", [round(x,3) for x in fork["history"]],
                  "normal and reversed caps", fork["normal"]["active"], fork["reversed"]["active"])


def price_school(folder=ROOT):
    law = json.loads((ROOT/"transitions/law.json").read_bytes())
    gauge = calibrate()
    worlds = {k: CASES[k] for k in ("weak", "healthy", "reserved")}
    worlds["final"] = (11, 33403, 567)
    jobs = [(name, cfg, arm, gauge if arm=="fixed" else law, True)
            for name, cfg in worlds.items() for arm in ("trend", "pooled", "reverse", "fixed")]
    jobs.append(("final", worlds["final"], "trend", law, False))
    results = {"comparison": {k:{} for k in worlds}}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for job, (name, arm, report, end) in zip(jobs, pool.map(trial, jobs), strict=True):
            tag = arm if job[-1] else "free"
            results["comparison"][name][tag] = report
            if tag == "trend":
                results[name] = end
    destination = Path(folder)/"price"
    destination.mkdir(exist_ok=True)
    for name, value in results.items():
        path = destination/f"{name}.json"
        if path.exists():
            if json.loads(path.read_bytes()) != value:
                raise ValueError(f"{name} diverged")
        else:
            with path.open("x", encoding="utf8") as f:
                json.dump(value, f, indent=2, allow_nan=False)
                f.write("\n")
    print(summary(results))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--inspect"]:
        for folder in (ROOT, ROOT/"transitions", ROOT/"price"):
            print(folder.name)
            inspect(folder)
    elif sys.argv[1:] == ["--price"]:
        price_school()
    else:
        transition_school(*sys.argv[1:])
