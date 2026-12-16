"""Pandora grows the kraken: the A to Z pipeline for a new body (owner, 2026-12-16 22:02 and 22:20 CET:
"let's call it the kraken. It will have a full body and 8 tentacles and live in simple water simulation" /
"you better be using pandora, I want to stress test and improve it as we go").

    python -m pandora grow "<the owner's words, naming the kraken>" --out spawn/local/kraken-<n>
    python -m pandora verify spawn/local/kraken-<n>

Roles. Pandora (this file) keeps the exact request, brings back earlier attempts, grounds the body in its card,
writes the wants sheet and the plan with every supplier labelled, fixes the test before running, compares the
evidence with it and files what is still open in Needs. The hive is asked one bounded question (which open link
to test next); its answer is recorded and checked, and never reaches the creature. Mendel (mendel/kraken.py)
reads the genome, refuses answers and code, says it back and regrows the mantle's ring. The live creature is
docs/kraken/kraken.js run by kraken/experiment.cjs in a separate Node process that loads no hive module.
"""
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

from . import creature, needs

OP = "pandora/kraken.py"
ROOT = creature.ROOT
SOURCES = (OP, "mendel/kraken.py", "autobrain/bodies/kraken.body.json", "kraken/kraken.shape.json", "kraken/genome.json",
           "kraken/grown/clock16/descriptor.json", "kraken/lab.cjs", "kraken/experiment.cjs", "docs/kraken/kraken.js",
           "water/web/water.js", "water/web/water_parts.json", "walk/web/libbug.js", "walk/web/seebug.js",
           "walk/web/seebug_parts.json", "walk/web/vbug.js", "walk/web/vbug_parts.json", "volumes/genome.py")
PATTERN = re.compile(r"\b(kraken|octopus|octopi|cephalopods?)\b", re.I)
HISTORY_FILES = ("water/octopus.py", "walk/DESIGN_tentacle.md", "autobrain/bodies/tentacle.body.json", "bodygen/README.md")
WORLDS = 10


def matches(goal):
    return bool(PATTERN.search(goal))


def sources():
    out = {}
    for p in SOURCES:
        data = (ROOT/p).read_bytes().replace(b"\r\n", b"\n")
        out[p] = hashlib.sha256(data).hexdigest()
    return out


def save(folder, key, value):
    with (Path(folder)/(key+".json")).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=1, sort_keys=True, ensure_ascii=False); f.write("\n")


def load(folder, key):
    return json.loads((Path(folder)/(key+".json")).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- A, B: accept, bring back experience
def history(goal, upto=None, db_path=None):
    """Earlier needs about cephalopods or arms, as the ledger stood (ids up to `upto`; verify passes the saved bound,
    since this run and later runs add needs of their own), and the earlier lines in the repository."""
    rows = []
    with needs.database(db_path) as db:
        if upto is None:
            upto = db.execute("SELECT COALESCE(MAX(id), 0) AS m FROM needs").fetchone()["m"]
        for r in db.execute("SELECT id, goal, operation, state, question FROM needs WHERE id <= ? ORDER BY id", (upto,)):
            if PATTERN.search(r["goal"] or "") or re.search(r"\b(tentacle|arm)\b", r["goal"] or "", re.I):
                rows.append(dict(id=r["id"], goal=r["goal"], operation=r["operation"], state=r["state"], question=r["question"]))
    files = []
    for p in HISTORY_FILES:
        text = (ROOT/p).read_text(encoding="utf-8")
        first = next((l.strip(' #"') for l in text.splitlines() if l.strip(' #"{')), "")
        files.append(dict(path=p, first_line=first[:200]))
    return dict(ledger_upto=upto, needs=rows, earlier_lines=files,
                note="Earlier octopus (water/octopus.py) = eight fish tails beating one shelf wave; earlier tentacle = one "
                     "MuJoCo arm in a tank wall. Neither had a mantle, a jet, its own sense of turning or a fetching arm.")


# ---------------------------------------------------------------- G, H, I, J: body, wants sheet, shelf, plan
def body():
    card = json.loads((ROOT/"autobrain/bodies/kraken.body.json").read_text(encoding="utf-8"))
    grown = subprocess.run(["node", "-e", "const L=require('./kraken/lab.cjs');const p=L.K.grow(L.card,L.shape);"
                            "console.log(JSON.stringify({arms:p.arms.length,pieces:p.arms[0].n,problems:p.problems,"
                            "funnel:p.funnel,mantle:p.mantle.length}))"], cwd=ROOT, capture_output=True, text=True, check=True)
    plan = json.loads(grown.stdout)
    unsaid = [c["field"] for c in card.get("cannot_say", [])]
    return dict(card=card["name"], sentence=card["sentence"], senses=sorted(card["senses"]), actions=sorted(card["actions"]),
                needs=[n["what"] for n in card["needs"]], grown=plan, cannot_say=unsaid,
                measured=[], assumed=["all of it: simulated body"], private="simulator truth (shrimp positions) reaches only the eye ring")


SHEET = [  # one line per need of the card; no implementation names (step H)
    dict(want="/kraken/approach", senses="eye", need="shrimp", effect="the kraken comes closer to a shrimp it sees",
         consumer="jet + funnel", wrong_reading="it turns away from a shrimp on its left"),
    dict(want="/kraken/turn-true", senses="statocyst", need="shrimp", effect="a turn asked for is the turn made, on any build",
         consumer="funnel", wrong_reading="a mirrored body circles away (L163)"),
    dict(want="/kraken/grip", senses="skin", need="grip", effect="a touched shrimp stays", consumer="suckers",
         wrong_reading="it touches shrimp and they dart off"),
    dict(want="/kraken/fetch", senses="held", need="mouth", effect="the held shrimp reaches the mouth, wherever the arm holds it",
         consumer="arm bends", wrong_reading="grips far out on the arm are never eaten"),
    dict(want="/kraken/drive", senses="energy", need="energy", effect="hunger raises the squeeze", consumer="jet",
         wrong_reading="a full kraken jets as hard as a starving one"),
]
PLAN = {   # step I/J: what supplies each line. kinds: learned volume | grown | hand scaffold | open gap
    "/kraken/approach": [dict(kind="learned volume", part="shelf Seer bearing_s<i> -> steer_s<i>", evidence="water/ fish and octopus, 3 seeds"),
                         dict(kind="grown", part="pulse ring 'Flash every 16 ticks' -> squeeze", evidence="volumes/genome.py exact replay; Mendel regrows it")],
    "/kraken/turn-true": [dict(kind="hand scaffold", part="birth trial: mean statocyst at funnel +1 minus at -1 sets the funnel gain",
                               evidence="this run", retire="a field that integrates the statocyst against the funnel copy")],
    "/kraken/grip": [dict(kind="hand scaffold", part="sucker closes where the skin is touched", evidence="this run",
                          retire="a learned local grip cell per piece (tentacle line: contact reflex)")],
    "/kraken/fetch": [dict(kind="learned volume", part="relay_avg_s3 cord from the root + a second from the grip piece", evidence="shelf relay, 3 seeds"),
                      dict(kind="hand scaffold", part="the elbow is latched where both cords first stand high; three joints fold",
                           evidence="this run", retire="a field that keeps its own fold (plastic seam latch)")],
    "/kraken/drive": [dict(kind="hand scaffold", part="drive = rest + (1 - rest) max(hunger, sight)", evidence="typed",
                           retire="a learned want line (pillbug: costs learned from tiredness)")],
}
TEST = {   # step F: fixed before the run (log/2026-12-16/2217-prediction-the-kraken-eight-arms-and-a-jet-in.md)
    "eats": "full eats 2-4 shrimp a day (30 days)",
    "turn-true": "mirrored+trial within 25% of full; trial reads +1 on 30/30 mirrored, -1 on 30/30 plain; mirrored+typed under a quarter of full",
    "steer-needed": "statocyst cut and eye cut under half of full",
    "fetch": "elbow eaten/grab > .85 and coil < .7; cord cut eats 0; reflex cut grabs 0",
    "restart": "restart from saved belief within 10% of full",
    "disconnected": "0 hive modules in the creature process, 0 model calls",
}


def judge(S, loaded):
    f = S["full"]["eaten"]
    return {
        "eats": 2 <= f <= 4,
        "turn-true": (abs(S["mirrored_trial"]["eaten"] - f) <= 0.25 * f and S["mirrored_trial"]["trial_signs"] == {"1": 30}
                      and S["full"]["trial_signs"] == {"-1": 30} and S["mirrored_typed"]["eaten"] < 0.25 * f),
        "steer-needed": S["statocyst_cut"]["eaten"] < 0.5 * f and S["eye_cut"]["eaten"] < 0.5 * f,
        "fetch": (S["full"]["eaten_per_grab"] > 0.85 and S["coil"]["eaten_per_grab"] < 0.7 and S["cord_cut"]["eaten"] == 0
                  and S["reflex_cut"]["grabs"] == 0),
        "restart": abs(S["restart"]["eaten"] - f) <= 0.1 * f,
        "disconnected": loaded == 0,
    }


# ---------------------------------------------------------------- K: the hive picks the next link (bounded, checked)
def next_link(ask, verdict, open_lines):
    choices = list(open_lines)
    asked = dict(role="Pandora asks the hive", options=choices,
                 prompt="Which open link of the kraken should the next experiment test? Answer with one want path.")
    try:
        raw = ask("You choose one experiment. Answer with one want path from the list.",
                  json.dumps(dict(verdict=verdict, open=choices)), 16,
                  grammar="root ::= " + " | ".join(f'"{c}"' for c in choices)).strip()
        if raw not in choices:
            return dict(asked, answer=raw, accepted=False, chosen=choices[0], by="Pandora (hive answer refused)")
        return dict(asked, answer=raw, accepted=True, chosen=raw, by="hive")
    except Exception as exc:          # the hive is not on this machine or failed: Pandora's own rule, recorded as such
        # recorded as "no answer" whatever the exception, so a replay of the saved (failed) call gives the same result
        return dict(asked, answer=None, error="no answer", accepted=False, chosen=choices[0],
                    by="Pandora's rule: the first failed line, else the first scaffold line, in sheet order")


# ---------------------------------------------------------------- L-R: Mendel, build and run in a separate process
def mendel_step():
    from mendel import kraken as M
    g = json.loads((ROOT/"kraken/genome.json").read_text(encoding="utf-8"))
    M.read(g)
    refused = {}
    for path, value in (("funnel.sign", -1), ("grip.fetch", "fist"), ("beat.note", "x => go()"), ("jet.newtons", 500)):
        try:
            M.vary(g, path, value); refused[path] = False
        except ValueError:
            refused[path] = True
    return dict(say_back=M.say_back(g), card_sentence=json.loads((ROOT/"autobrain/bodies/kraken.body.json").read_text(encoding="utf-8"))["sentence"],
                regrow=M.regrow(g), refused=refused, child=dict(path="grip.fetch", value="coil", runs_as="arm 'coil'"))


def live(folder):
    env = {"PATH": __import__("os").environ.get("PATH", ""), "OUTDIR": str(Path(folder).resolve()), "OUT": "live", "WORLDS": str(WORLDS)}
    procs = [subprocess.Popen(["node", "kraken/experiment.cjs"], cwd=ROOT, env=dict(env, SHARD=f"{i}/4"),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(4)]
    if any(p.wait() for p in procs):
        raise ValueError("Live creature run failed")
    subprocess.run(["node", "kraken/experiment.cjs"], cwd=ROOT, env=dict(env, MERGE="4"), check=True, capture_output=True)
    for i in range(4):
        (Path(folder)/f"live.shard{i}.json").unlink()
    out = Path(folder)/"live.json"; data = json.loads(out.read_text(encoding="utf-8")); out.unlink()
    return data


def evaluate(data):
    S, loaded = data["summary"], data["hive_modules_loaded"]
    verdict = judge(S, loaded)
    return dict(summary=S, verdict=verdict, hive_modules_loaded=loaded, model_calls_in_creature=0,
                trace_sha256=creature.digest(data["arms"]), worlds=data["worlds"], mixes=data["mixes"])


# ---------------------------------------------------------------- S-Z: open lines, needs, receipt
FAILED_LINE = {"eats": "/kraken/approach", "turn-true": "/kraken/turn-true", "steer-needed": "/kraken/approach",
               "fetch": "/kraken/fetch", "restart": "/kraken/turn-true"}


def open_lines(verdict):
    """Lines still open, in sheet order: first those whose fixed test failed, then those a hand scaffold supplies."""
    order = [w["want"] for w in SHEET]
    failed = {FAILED_LINE[k] for k, ok in verdict.items() if not ok and k in FAILED_LINE}
    scaffold = {w for w, ps in PLAN.items() if any(p["kind"] in ("hand scaffold", "open gap") for p in ps)}
    return [w for w in order if w in failed] + [w for w in order if w in scaffold and w not in failed]


def stages(verdict):
    s = dict.fromkeys("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "pending")
    s.update(A="owner request kept verbatim", B="needs + earlier octopus/tentacle lines", C="card needs (hive not asked to decompose)",
             D="5 want lines", E="rival per line (typed sign, coil, cuts)", F="test fixed in the log before the run",
             G="body card + grown plan", H="wants sheet", I="shelf parts named", J="plan, suppliers labelled",
             K="hive asked for the next link (bounded)", L="scaffolds named with what retires them",
             M="Mendel reads the genome", N="no new word", O="one child: fetch coil", P="say-back + regrow",
             Q="grown in Node", R="matched worlds", S="separate process, no hive module", T="closed loop, 60 s days",
             U="cuts: eye, statocyst, cord, reflex, clock; mirrored body; old water", V="simulation only: no hardware",
             W="no body", X="evaluator compares with the fixed test", Y="evidence + open lines", Z="open")
    return s


def publish(folder, goal, result, digest):
    with needs.database() as db:
        key = needs.remember(db, dict(goal=goal, operation=OP, attempt="Pandora kraken route", measurements=result["verdict"],
                                      expected={k: True for k in result["verdict"]}), str(Path(folder).resolve()),
                             fingerprint="kraken:" + str(Path(folder).resolve()))
        child = None
        nxt = result["next"]["chosen"]
        gap = dict(goal=f"Kraken {nxt}: replace the hand scaffold or close the gap", operation="kraken / " + nxt,
                   attempt="next link", measurements={"source": digest})
        old = db.execute("SELECT id FROM needs WHERE goal=? AND operation=?", (gap["goal"], gap["operation"])).fetchone()
        child = old["id"] if old else needs.remember(db, gap, str(Path(folder).resolve()))
        with db:
            needs.link(db, key, dict(related=child, relation="requires", reason=nxt))
            needs.event(db, key, "pipeline", dict(digest=digest, verdict=result["verdict"], child=child))
            db.execute("UPDATE needs SET state='seeking help',question=?,need=?,test=?,evidence=? WHERE id=?",
                       (f"Which supplier replaces the scaffold on {nxt}?", nxt, "Rerun the fixed kraken test", digest, key))
        return dict(need=key, child=child)


def run(goal, folder, ask, emit, upto=None):
    hist = history(goal, upto); emit("history", hist)
    b = body(); emit("body", b)
    if b["grown"]["problems"]:
        return dict(status="clarify", question="The card and shape disagree: " + "; ".join(b["grown"]["problems"]))
    emit("sheet", dict(request=goal, wants=SHEET))
    emit("plan", dict(lines=PLAN, test=TEST))
    m = mendel_step(); emit("mendel", m)
    if not (m["regrow"]["same"] and all(m["refused"].values())):
        return dict(status="clarify", question="Mendel could not read or regrow the genome")
    data = live(folder)
    ev = evaluate(data); emit("evidence", ev)
    lines = open_lines(ev["verdict"])
    nxt = next_link(ask, ev["verdict"], lines)
    return dict(status="seeking help" if lines else "resolved", verdict=ev["verdict"], open=lines, next=nxt,
                limits=["simulated water and body", "hand scaffolds listed in plan.json", "one minute days, 3 shelf mixes x 10 worlds"])


def grow(goal, out):
    if not matches(goal):
        raise ValueError("Not a kraken request")
    from . import hive
    from .development import Recorder
    folder = Path(out); folder.mkdir(parents=True, exist_ok=False)
    context = dict(operation=OP, request=goal, origin="owner", sources=sources(), model=hive.MODEL)
    save(folder, "request", context)
    reader = Recorder(folder, hive.consult)
    result = run(goal, folder, reader, lambda k, v: save(folder, k, v))
    save(folder, "pipeline", stages(result.get("verdict", {})))
    save(folder, "result", result)
    receipt = dict(digest=creature.digest([context, [{k: c.get(k) for k in ("role", "prompt", "raw", "error")} for c in reader.calls],
                                           result]), status=result["status"], verdict=result.get("verdict"),
                   hive_calls=len(reader.calls), hive_answered=sum(1 for c in reader.calls if "raw" in c))
    save(folder, "verified", receipt)
    if result["status"] != "clarify":
        save(folder, "needs", publish(folder, goal, result, receipt["digest"]))
    return receipt


def verify(folder):
    """Replay without new model calls: same suppliers, same body, same Mendel reading, same creature trace."""
    folder = Path(folder); context = load(folder, "request")
    if context["operation"] != OP or context["sources"] != sources():
        raise ValueError("Changed kraken suppliers")
    calls = sorted(folder.glob("call-*.json"))
    def replay(role, prompt, limit, **options):
        if not calls:
            raise ValueError("no recorded hive answer")
        row = json.loads(calls.pop(0).read_text(encoding="utf-8"))
        if "raw" not in row:
            raise ValueError(row.get("error", "no answer"))
        return row["raw"]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        fresh = {}
        result = run(context["request"], tmp, replay, lambda k, v: fresh.__setitem__(k, v), upto=load(folder, "history")["ledger_upto"])
    for k, v in fresh.items():
        if creature.digest(json.loads(json.dumps(v))) != creature.digest(load(folder, k)):
            raise ValueError("Changed evidence: " + k)
    if creature.digest(json.loads(json.dumps(result))) != creature.digest(load(folder, "result")):
        raise ValueError("Changed result")
    return dict(verified=True, status=result["status"], verdict=result["verdict"], next=result["next"]["chosen"])
