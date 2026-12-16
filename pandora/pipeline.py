"""Coordinate the offline T1 pipeline. Publication is local to Needs."""
import json
from pathlib import Path
import subprocess
import sys

from . import creature, hive, needs, t1, want_contract as contract
from .development import Recorder
from volumes import ladder

OP = "pandora/pipeline.py"
ROOT = creature.ROOT
SOURCES = (OP, "pandora/creature.py", "autobrain/bodies/bolt.body.json", "pandora/want_contract.py", "pandora/travel_cases.mjs", "pandora/light_world.mjs",
           "pandora/travel_school.py", "pandora/travel_runtime.py", "mendel/travel.py",
           "volumes/ladder.py", "volumes/shelves.py", "volumes/door.py", "volumes/field_board.py",
           "volumes/genome.py", "volumes/portable.py", "volumes/engine.py", "docs/fly/fly_field.js",
           "docs/fly/fly_parts.js", "docs/sphero/twin.mjs", "sphero/operation.py", "pandora/workbench.py",
           "pandora/t1.py", "pandora/hive.py", "pandora/development.py", "agent_shelf/dish/words.py")
SEEDS = (1, 2, 3)


def sources():
    import hashlib
    return {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES}


def read(folder, key):
    return json.loads((Path(folder)/(key+".json")).read_bytes())


def save(folder, key, value):
    with (folder/(key+".json")).open("xb") as file:
        file.write(ladder.canon(value).encode("utf-8"))


def execute(context, ask, emit):
    original = context["request"]
    card, records = contract.body(context["source"])
    emit("body", card)
    brief = dict(want=original, body="T1", origin=context["origin"],
                 observations=card["evidence"], sessions=len(records),
                 scope="offline, no release", constraints=context["constraints"])
    if context.get("discrepancy"):
        brief["discrepancy"] = context["discrepancy"]
    reading = contract.decompose(ask, brief)
    emit("translation", reading)
    base = dict(release=False, body="T1", origin=context["origin"], autonomous=False)
    if (reading["job"] != "travel memory" or reading["evidence"] != "odometry"
            or reading["rival"] == "unknown"):
        return dict(**base, status="clarify", question=(
            "Which outcome should change, and what would T1 observe if it happened?"),
            reason=reading["job"])
    sheet, plan = contract.contract(original, reading, card)
    emit("sheet", sheet)
    emit("plan", plan)
    if context["constraints"].get("intake_only"):
        return dict(**base, status="intake", score=contract.validate(sheet, plan),
                    question="Can the field retain the effect of a delivered roll?")
    from . import travel_school as school
    line = plan["lines"][0]
    order = line["by"][0]
    clash = sheet["scope"]["wants"][0]["clash"]
    if (line["want"] != "/T1/retain" or order["kind"] != "gap"
            or order["order"]["port"] != "travel" or order["order"]["test"] != clash["rules_out"]):
        raise ValueError("Unsupported school order")
    margin = clash["expect"][0]["min_gap"]
    data = school.cases()
    aliases = [a["i"] for a,b in zip(data["exam"][3::5], data["exam"][4::5], strict=True)
               if a["requested"] != b["requested"] and a["packets"] == b["packets"]]
    emit("partitions", {k:creature.digest(v) for k,v in data.items()})
    results = []
    for seed in SEEDS:
        run = school.investigate(seed, data, records, margin)
        emit("seed-"+str(seed),run)
        metrics = run["exam"]["metrics"]
        results.append(dict(seed=seed, delay=run["selected"]["delay_ticks"],
                            parent_delay=run["candidates"][0]["genome"]["delay_ticks"],
                            variation_attempted=bool(run["work"]), parent_metrics=run["parent_exam"]["metrics"], passed=run["screen"],
                            restarts=run["restarts"], metrics=metrics))
    passed = all(r["passed"] for r in results)
    if not passed:
        port, gap = "experience → recall", "Restore the contribution of field memory on held-out histories."
    elif aliases:
        port, gap = "intent versus delivery", "Which signal distinguishes a vetoed intention from waiting?"
    else:
        port, gap = "surface response", "Can the field recover when the surface changes?"
    return dict(**base, status="seeking help", isolated_memory_screen=passed,
                seeds=results, recordings=[r["id"] for r in records], question=gap,
                limits=["pending independent intent check", "simulated matched histories",
                        "frozen readout", "no live motor selector", "no adaptation or promotion"],
                next_port=port, veto_wait_aliases=aliases, detected_by="evaluator")


def stages(result):
    states = dict.fromkeys("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "pending")
    states.update(A="request", B="saved T1 history", C=result["status"])
    if result["status"] != "clarify":
        states.update(C="bounded interpretation", D="two fixed dependencies", E="hive rival",
                      F="independent interpretation pending", G="observed body", H="sheet",
                      I="fixed shelf selection", J="plan", K="travel", L="field school requested")
    if result.get("seeds"):
        states.update(M="experimental parent", N="delay only", O="bounded variation",
                      P="Python readback only, CUE pending", Q="field board",
                      R="matched exam", S="isolated restart", T="fixed histories only",
                      U="cut, restore, reset, shuffle and swap", V="hold", W="offline",
                      X="evaluator", Y="evidence")
    states["Z"] = "open"
    return states


def publish(folder, context, result, digest):
    obs = dict(goal=context["request"],operation=OP,attempt="Offline T1 capability check",
               measurements=result, expected={"autonomous":True})
    with needs.database() as db:
        key = needs.remember(db,obs,str(folder.resolve()),fingerprint="pipeline:"+str(folder.resolve()))
        child = None
        if result.get("next_port"):
            gap = dict(goal=result["question"],operation="T1 / "+result["next_port"],
                       attempt="Independent evaluation",measurements={"source":digest})
            old = db.execute("SELECT id FROM needs WHERE goal=? AND operation=?",
                             (gap["goal"],gap["operation"])).fetchone()
            if old:
                child = old["id"]
            else:
                child = needs.remember(db,gap,str(folder.resolve()))
        with db:
            if child:
                needs.link(db,key,dict(related=child,relation="requires",reason=result["question"]))
            if context.get("parent"):
                needs.link(db,context["parent"],dict(related=key,relation="requires",
                                                     reason="Follow-up on a recorded discrepancy"))
            needs.event(db,key,"pipeline",dict(digest=digest,status=result["status"],child=child))
            db.execute("UPDATE needs SET state='seeking help',question=?,need=?,test=?,evidence=? WHERE id=?",
                       (result["question"],result.get("next_port",result["status"]),
                        "Repeat the original want after resolving the missing port.",digest,key))
        return dict(need=key,child=child)


def grow(goal,out,*,parent=None,intake_only=False,agreed_test=None):
    if not goal.strip():
        raise ValueError("Missing want")
    folder=Path(out)
    folder.mkdir(parents=True,exist_ok=False)
    discrepancy = None
    if parent is not None:
        with needs.database() as db:
            row = needs.get(db,parent)
            if row["state"] == "resolved" or (row["goal"] == goal and row["operation"] == OP):
                raise ValueError("Expected a distinct unresolved parent")
            discrepancy = {k:row[k] for k in ("goal","operation","need","question","evidence")}
    context = dict(operation=OP,request=goal,origin="linked need" if parent else "owner",
                   parent=parent,discrepancy=discrepancy,
                   constraints=dict(intake_only=intake_only,agreed_test=agreed_test),
                   source=t1.history(),sources=sources(),model=hive.MODEL,model_hash=hive.model_hash())
    save(folder,"request",context)
    reader=Recorder(folder,hive.consult)
    result=execute(context,reader,lambda k,v: save(folder,k,v))
    save(folder,"pipeline",stages(result))
    save(folder,"evidence",result)
    receipt=record(context,reader.calls,result)
    subprocess.run([sys.executable,"-B","-m","pandora.pipeline",str(folder.resolve()),receipt["digest"]],
                   cwd=ROOT,check=True)
    save(folder,"verified",receipt)
    ids=publish(folder,context,result,receipt["digest"])
    save(folder,"needs",ids)
    return dict(**receipt,**ids)


def record(context,calls,result):
    return dict(digest=creature.digest([context,calls,result]),status=result["status"],
                isolated_memory_screen=result.get("isolated_memory_screen"),
                release=False,question=result["question"])


def verify(folder,expected=None):
    context=read(folder,"request")
    if context["operation"] != OP or context["sources"] != sources():
        raise ValueError("Changed pipeline suppliers")
    calls=[]
    def replay(role,prompt,limit,**options):
        row=read(folder,"call-1")
        if calls or row != dict(role=role,prompt=prompt,limit=limit,raw=row["raw"],**options):
            raise ValueError("Changed translation")
        calls.append(row)
        return row["raw"]
    def compare(k,v):
        if creature.digest(read(folder,k)) != creature.digest(v):
            raise ValueError("Changed pipeline evidence "+k)
    result=execute(context,replay,compare)
    compare("pipeline",stages(result))
    compare("evidence",result)
    receipt=record(context,calls,result)
    if expected is None:
        compare("verified",receipt)
    elif expected != receipt["digest"]:
        raise ValueError("Changed receipt")
    return receipt


if __name__ == "__main__":
    from .pipeline import verify as check
    check(sys.argv[1],sys.argv[2])

