"""Reopen the failed one-shot school with two alternative context measurements."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .seebug_learned import CASES, school, fork, calibrate

LAB = Path(__file__).resolve().parents[1]/"ouroboros/seebug-learned/context"


def run():
    with ThreadPoolExecutor(max_workers=5) as pool:
        variants = ("size", "confidence")
        trained = dict(zip(variants, pool.map(lambda x: school(context=x), variants)))
        worlds = dict(CASES, hold=(29, 33288, 699))
        gauge = calibrate()
        jobs = []
        for name, cfg in worlds.items():
            for kind in variants:
                jobs.append((name, "learned", trained[kind]["law"], kind, cfg))
            jobs.append((name, "exchange", trained["confidence"]["law"], "confidence", cfg))
            if name == "hold":
                jobs.extend((name, a, gauge, None, cfg) for a in ("blank", "fixed"))
        results = {"schools": trained}
        data = {n: {} for n in worlds}
        for job, (name, arm, report, end) in zip(jobs, pool.map(fork, jobs), strict=True):
            tag = job[3] if arm == "learned" else arm
            data[name][tag] = report
            if tag == "confidence":
                results[name] = end
    return dict(results, comparison=data)


def replay(folder=LAB):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    for name, value in run().items():
        path = folder/f"{name}.json"
        if path.exists():
            if json.loads(path.read_bytes()) != value:
                raise ValueError(f"{name} diverged")
        else:
            with path.open("x", encoding="utf8") as f:
                json.dump(value, f, indent=2, allow_nan=False)
                f.write("\n")
        if name == "comparison":
            for case, arms in value.items():
                print(case, {a: (sum(v["prior"]), sum(v["unseen"]), v["caps"], v["rewards"],
                                 sum(t["hit"] for t in v.get("walk", []))) for a,v in arms.items()})
        if name == "schools":
            print({k:v["law"] for k,v in value.items()})


def continue_hold(folder=LAB):
    from .seebug_recovery import practice, grade, walk, challenge, train
    path = Path(folder)
    state = json.loads((path/"hold.json").read_bytes())
    after, _, mask, rewards = train(state, list(practice(33289, 2048)), switch=0)
    record = dict(state=after, caps=sum(mask), rewards=sum(rewards),
                  prior=grade(after, challenge(32502, 21), False),
                  unseen=grade(after, challenge(33278, 27), False),
                  walk=walk(after, 29, False))
    target = path/"continued.json"
    if target.exists():
        if json.loads(target.read_bytes()) != record:
            raise ValueError("continuation diverged")
    else:
        with target.open("x", encoding="utf8") as f:
            json.dump(record, f, indent=2, allow_nan=False)
            f.write("\n")
    print(record["prior"], record["unseen"], record["caps"], sum(t["hit"] for t in record["walk"]))


def release(folder=LAB, sustain=False):
    """Continue the confidence school on weaker copies of the same reader."""
    path = Path(folder)
    prior = json.loads((path/"schools.json").read_bytes())["confidence"]["law"]
    low = school(96, "confidence", 1.4, 1000, prior, sustain)
    mid = school(96, "confidence", 3, 2000, low["law"], sustain)
    law = mid["law"]
    # Exchange only the added rewards. Preserve all earlier evidence.
    flip = dict(law, gain=[2*a-b for a, b in zip(prior["gain"], law["gain"], strict=True)])
    worlds = dict(CASES, hold=(29, 33288, 699), final=(29, 33292, 799))
    if sustain:
        worlds["test"] = (11, 33293, 611)
    jobs = []
    for name, cfg in worlds.items():
        jobs.append((name, "learned", law, "confidence", cfg))
        if name in (("weak", "test") if sustain else ("weak", "healthy", "hold", "final")):
            jobs.append((name, "reverse_added", flip, "confidence", cfg))
        if name == ("test" if sustain else "final"):
            jobs.extend([(name, "original", prior, "confidence", cfg),
                         (name, "fixed", calibrate(), None, cfg),
                         (name, "blank", None, None, cfg)])
    comparisons = {n: {} for n in worlds}
    states = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name, arm, report, end in pool.map(fork, jobs):
            comparisons[name][arm] = report
            if arm == "learned":
                states[name] = end
    result = dict(law=law, intermediate=low["law"], cases=comparisons, states=states)
    target = path/("sustained.json" if sustain else "release.json")
    if target.exists():
        if json.loads(target.read_bytes()) != result:
            raise ValueError("release diverged")
    else:
        with target.open("x", encoding="utf8") as f:
            json.dump(result, f, indent=2, allow_nan=False)
            f.write("\n")
    print(law)
    for name, arms in comparisons.items():
        print(name, {k: (sum(a["prior"]), sum(a["unseen"]), a["caps"], a["rewards"],
                         sum(t["hit"] for t in a["walk"]) if "walk" in a else None)
                     for k, a in arms.items()})


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--sustained"]:
        release(sustain=True)
        sys.exit()
    if sys.argv[1:] == ['--release']:
        release()
        sys.exit()
    replay(*sys.argv[1:])
    continue_hold(*sys.argv[1:])
    release(*sys.argv[1:])
    release(*sys.argv[1:], sustain=True)
