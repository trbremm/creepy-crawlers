"""Translate a bounded want into the existing wants-sheet and plan formats."""
import hashlib
import json
import math
from statistics import median
from pathlib import Path

from sphero import operation
from volumes import ladder
from . import workbench

ROLE = ("Classify the WANT, not the equipment. Return the letter of the closest offline test. "
        "A and B both test memory for travel after a roll. Pick the most relevant rival. "
        "C is for ambiguous requests, D for a different job. Never issue motor commands.")
OPTIONS = {
    "A": ("travel memory", "odometry", "current speed"),
    "B": ("travel memory", "odometry", "command alone"),
    "C": ("unclear", "unknown", "unknown"),
    "D": ("other capability", "unknown", "unknown"),
}
GRAMMAR = 'root ::= "A" | "B" | "C" | "D"'


def decompose(ask, request):
    if request["constraints"].get("agreed_test") == "travel-memory":
        prompt = json.dumps(request, ensure_ascii=False, sort_keys=True)
        rival = ask("The agreed test is delayed travel memory from odometry. "
                    "Which simpler explanation is the most useful comparison for this request?",
                    prompt, 16, grammar='root ::= "current speed" | "command alone"').strip()
        if rival not in ("current speed", "command alone"):
            raise ValueError("Invalid comparison")
        return dict(job="travel memory", evidence="odometry", rival=rival,
                    source="explicit test and hive comparison")
    prompt = json.dumps(dict(context=request, choices=OPTIONS), ensure_ascii=False, sort_keys=True)
    prompt += "\nWANT: " + request["want"] + "\nClosest test letter:"
    raw = ask(ROLE, prompt, 8, grammar=GRAMMAR).strip()
    if raw not in OPTIONS:
        raise ValueError("Invalid decomposition")
    # A model vote alone cannot supply an absent observation or a goal.
    import re
    if raw in ("A", "B") and not (
            re.search(r"\b(remember|recall|memory|retain|after|stopped)\b", request["want"], re.I)
            and re.search(r"\b(roll|rolled|travel|moved|motion|distance|movement)\b", request["want"], re.I)):
        raw = "C"
    job, evidence, rival = OPTIONS[raw]
    return dict(job=job, evidence=evidence, rival=rival)


def body(source):
    records, examples = [], []
    for item in source["records"]:
        _, session, raw = workbench.recording(item["id"])
        if (operation.identity(session) != source["body"] or session["model"] != "Sphero BOLT"
                or hashlib.sha256(raw).hexdigest() != item["digest"]):
            raise ValueError("T1 trace mismatch")
        if session.get("choice") not in ("east", "north", "wait"):
            continue
        rows = list(map(json.loads, raw.splitlines()))
        report = operation.summarize(rows)
        if (rows[-1]["event"] != "finished" or not report["fresh"] or not report["power_ok"]
                or report["failed"] or report["last_speed_mm_s"] >= 10):
            continue
        samples = [r for r in rows if r["event"] == "sample"]
        commands = {r["frame"]: r for r in rows if r["event"] == "command"}
        moving = [i for i, r in enumerate(samples) if commands.get(r["frame"], {}).get("motor")]
        start = moving[0] if moving else 0
        if start+24 >= len(samples):
            continue
        if moving and not report["stop_requested"]:
            continue
        direction = [0, 0]
        if moving:
            angle = -math.radians(commands[samples[start]["frame"]]["heading_degrees"])
            direction = [round(math.cos(angle), 8), round(math.sin(angle), 8)]
        packets = []
        for i in range(start, start+24):
            a, b = [s["sample"]["position"] for s in samples[i:i+2]]
            packets.append(dict(increment=[y-x for x,y in zip(a,b,strict=True)],
                                delivered=direction if i in moving else [0,0],
                                query=direction if i-start >= 22 else [0,0]))
        records.append(dict(id=item["id"], choice=session["choice"], ticks=len(samples),
                            peak_mm=report["peak_mm"], median_ms=report["median_ms"],
                            max_gap_ms=report["max_gap_ms"], heading=direction))
        examples.append(dict(id=item["id"], packets=packets))
    if not examples:
        raise ValueError("No compatible, settled T1 exploration recordings")
    root = Path(__file__).resolve().parents[1]
    prior = json.loads((root/"autobrain/bodies/bolt.body.json").read_bytes())
    if prior["body"]["locomotion"] != "roll":
        raise ValueError("Unexpected body prior")
    card = dict(prior=dict(name=prior["name"], simulated_tick_ms=prior["tick_ms"],
                           timing_adopted=False), format="observed-body", version=1, name="T1", locomotion="roll",
                evidence=["odometry from locator increments", "current speed", "command log"],
                origin="recorded, relative heading per session", records=records,
                median_ms=median(r["median_ms"] for r in records),
                cannot_say=["global heading","verified impact","external position","wheel torque"],
                missing="absent samples are not zero", release=False)
    return card, examples


def contract(goal, reading, card):
    if (reading["job"] != "travel memory" or reading["evidence"] != "odometry"
            or reading["rival"] == "unknown"):
        raise ValueError("Insufficient body distinction")
    def port(role, code, sign, limits):
        return dict(role=role, code=code, sign=sign, range=limits, tick_ms=100)
    ports = dict(increment=port("sense","arrow","local forward and left metres per interval",[-.1,.1]),
                 delivered=port("sense","arrow","delivered direction, local axes",[-1,1]),
                 query=port("internal","arrow","hypothetical repeated direction",[-1,1]),
                 travel=port("internal","whole","estimated travel in mm",[-500,500]),
                 explore=port("need","flag","explore when available",[0,1]),
                 intent=port("act","arrow","local forward and left",[-1,1]))
    def line(key, job, senses, output, situations, rival, keep, change):
        return dict(id=key, does=job, senses=senses, acts=[output], needs=["explore"],
                    clash=dict(situations=situations, rules_out=rival,
                               expect=[dict(port=output,tick=23,differ=[0,1],
                                            min_gap=5 if key=="retain" else .1)]),
                    paraphrases=dict(keep=keep, change=change))
    wants = [line("retain","hold",["increment","delivered","query"],"travel",
                  [dict(history=h, query=[1,0]) for h in ("free","blocked")],reading["rival"],
                  "Recall whether a roll worked", "Report only the current speed"),
             line("explore","choose",["travel"],"intent",
                  [dict(history=h) for h in ("learnable east","learnable north")],"fixed direction",
                  "Investigate learnable change","Seek the largest flash")]
    sheet = dict(format="wants-sheet", version=1, sentence=goal, written_by="pandora",
                 judged_by="pending independent interpretation", body_sha256=ladder.sha(card),
                 scope=dict(id="T1", ports=ports, wants=wants))
    errors, lines = ladder.check_sheet(sheet)
    plan = dict(format="capability-plan",version=1,sheet_sha256=ladder.sha(sheet),
                lines=[dict(want=k,by=[dict(kind="gap",order=dict(
                    port=v["acts"][0], range=ports[v["acts"][0]]["range"],density=1,
                    test=v["clash"]["rules_out"]))]) for k,v in lines.items()])
    validate(sheet, plan)
    return sheet, plan


def validate(sheet, plan):
    errors, lines = ladder.check_sheet(sheet)
    defects, _, score = ladder.check_plan(plan,sheet,lines)
    if errors or defects:
        raise ValueError("; ".join(errors+defects))
    return score

