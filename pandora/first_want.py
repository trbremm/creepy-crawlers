"""First intrinsic drive for Pandora's T1 twin. No hardware entry point."""
import json
from pathlib import Path
from statistics import median
import subprocess
import sys

from volumes import engine, genome
from . import creature, hive, light_lab, needs, t1
from .development import Recorder

OP = "pandora/first_want.py"
SOURCES = (OP, "pandora/first_want.mjs", "pandora/want_trials.mjs",
           *light_lab.SOURCES, *t1.SOURCES)
ACTIONS = ("east", "north", "wait")
SEEDS = [127, 331, 557]


def gene():
    # The same circuit computes pure drive (prior=0) and action priority.
    nodes = {
        "opposite": genome.node("half", "@after"),
        "progress": genome.node("add", "@before", "opposite.out"),
        "interest": genome.node("add", "progress.out", "@prior"),
    }
    module = dict(inputs={k: "scalar" for k in ("before", "after", "prior")},
                  nodes=nodes, outputs={"want": dict(type="scalar", source="interest.out")})
    return dict(version=1, entry="explore", modules={"explore": module}, cases=[])


def simulate(payload):
    result = subprocess.run(["node", "pandora/want_trials.mjs"], cwd=creature.ROOT,
                            input=json.dumps(payload, allow_nan=False), text=True,
                            capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError(result.stderr)
    return json.loads(result.stdout)


def plan_for(ask, goal, observations):
    grammar = ('root ::= first " / " rate\nfirst ::= "east" | "north" | "wait"'
               '\nrate ::= "0.25" | "0.4" | "0.5"')
    raw = ask(
        "Pick a first virtual experiment and adaptation rate for learning to predict "
        "light. Higher rates learn faster but can chase noise. Use the saved evidence. "
        "The first want is exploration through learning progress. No physical commands.",
        json.dumps(dict(goal=goal, observations=observations)), 32, grammar=grammar)
    first, rate = raw.split(" / ")
    if first not in ACTIONS or rate not in ("0.25", "0.4", "0.5"):
        raise ValueError("Invalid exploration proposal")
    return dict(first=first, rate=float(rate))


def execute(ask, context, save):
    rows = light_lab.recorded(context["source"])
    observations = [{k: v for k, v in r.items() if k != "frames"} for r in rows]
    baseline = median(r["start"] for r in rows if r["mode"] == "observe" and r["start"] is not None)
    plan = plan_for(ask, context["request"], observations)
    dna = gene()
    compiled = engine.Compiler(dna).build(prune_dead=True)
    motor = t1.motor_table()
    save("genome", dna)
    save("motor", motor)
    base = dict(baseline=baseline, plan=plan, program=compiled, table=motor["table"])
    save("settings", base)
    checks = []
    for seed in SEEDS:
        runs = simulate(dict(base, seed=seed))
        save(f"episodes-{seed}", runs)
        for i, run in enumerate(runs):
            if run["journal"][0]["choice"] != plan["first"]:
                raise ValueError("Hive choice disconnected")
            if not (run["cuts"]["live"] > 0 and all(run["cuts"][k] == 0 for k in t1.CUTS)):
                raise ValueError("Motor route failed")
            checks.append(dict(seed=seed, room=i, **{k: run[k] for k in
                               ("early", "changed", "total", "gap", "comparisons")}))
    review = ask(
        "Review these virtual results. Early covers 18 choices. Changed covers 24 after "
        "the pattern moved. Gap names actions with persistent unpredictable observations. "
        "Identify one limitation and ask one question. Do not prescribe movement.",
        json.dumps(dict(goal=context["request"], plan=plan, trials=[
            {k: v for k, v in c.items() if k != "comparisons"} for c in checks])), 96)
    return dict(plan=plan, checks=checks, review=review, physical="unverified",
                replay_only=True, recordings=[r["id"] for r in rows])


def receipt(context, calls, result):
    return dict(digest=creature.digest([context, calls, result]),
                physical="unverified", retention="second half replayed from memory")


def grow(goal, out):
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=False)
    context = dict(operation=OP, request=goal, source=t1.history(), model=hive.MODEL,
                   model_hash=hive.model_hash(), sources=creature.sources(sys.modules[__name__]))
    hive.save(folder, "request", context)
    reader = Recorder(folder, hive.consult)
    result = execute(reader, context, lambda k, v: hive.save(folder, k, v))
    hive.save(folder, "evidence", result)
    record = receipt(context, reader.calls, result)
    subprocess.run([sys.executable, "-B", "-m", "pandora.first_want", str(folder.resolve()),
                    record["digest"]], cwd=creature.ROOT, check=True)
    hive.save(folder, "verified", record)
    gaps = [c["gap"] for c in result["checks"] if c["gap"]]
    if gaps:
        obs = dict(goal=goal, operation=OP, measurements=dict(gaps=gaps),
                   attempt="Learning progress in three virtual rooms")
        with needs.database() as db:
            key = needs.remember(db, obs, str(folder.resolve()))
            with db:
                needs.event(db, key, "exploration review", result)
                db.execute("UPDATE needs SET state='seeking help',question=?,need=?,test=?,evidence=? WHERE id=?",
                           (result["review"], "Explain persistent light prediction errors.",
                            "Compare repeated and unpredictable changes on fresh traces.",
                            record["digest"], key))
            print("Exploration need", key)
    return record


def verify(folder, expected=None):
    def read(key):
        return json.loads((Path(folder) / (key + ".json")).read_bytes())

    context = read("request")
    if (context["operation"] != OP or context["model"] != hive.MODEL
            or context["model_hash"] != hive.model_hash()
            or context["sources"] != creature.sources(sys.modules[__name__])):
        raise ValueError("Exploration supplier changed")
    calls = []

    def replay(role, prompt, limit, **opts):
        row = read(f"call-{len(calls)+1}")
        if row != dict(role=role, prompt=prompt, limit=limit, raw=row["raw"], **opts):
            raise ValueError("Exploration prompt changed")
        calls.append(row)
        return row["raw"]

    def compare(key, data):
        if creature.digest(data) != creature.digest(read(key)):
            raise ValueError("Changed exploration evidence " + key)

    result = execute(replay, context, compare)
    compare("evidence", result)
    for seed in SEEDS:
        runs = read(f"episodes-{seed}")
        resumed = simulate(dict(read("settings"), seed=seed, resume=[r["checkpoint"] for r in runs]))
        if resumed != [r["journal"][48:] for r in runs]:
            raise ValueError("Restored memory changed subsequent choices")
    record = receipt(context, calls, result)
    if expected is None:
        compare("verified", record)
    elif expected != record["digest"]:
        raise ValueError("Changed exploration receipt")
    return record


if __name__ == "__main__":
    from .first_want import verify as check
    check(sys.argv[1], sys.argv[2])

