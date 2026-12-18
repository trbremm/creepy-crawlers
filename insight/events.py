"""Trusted extraction contract for paired, marked event streams."""
from copy import deepcopy

from mendel.experiment import ROOT, load
from pandora.recipe_hive import Supplier, execute

PUPILS = "erasure/events/results.json"
EVIDENCE = "erasure/events/live.json"
CONTRACT = ({PUPILS, EVIDENCE, "mendel/event_contact.py", "volumes/event_sheet.mjs"},
            {"Ouroboros": "event-pupils", "Mendel": "event-genes",
             "Voice tissue": "event-contact", "Pandora": "paired-events"})
FILES = {PUPILS, EVIDENCE, "insight/events.py", "erasure/events/exam.mjs",
         "erasure/events/school.py", "mendel/ouro_temporal.py", "mendel/voice.py",
         "volumes/event_sheet.mjs", "volumes/ouro_temporal.mjs", "volumes/voice.mjs"}


def pupils(ctx):
    return [r for r in load(ROOT/PUPILS) if r["seed"] in ctx["seeds"]]


def validated(ctx, rows):
    from mendel.event_contact import grow
    for row in rows:
        grow(row["genome"])
    return rows


def connect(rows, swap):
    rows = deepcopy(rows)
    for row in rows:
        pair = row["best"]["pair"]
        row["genome"]["contact"] = [5-i for i in pair] if swap else list(pair)
    return rows


def isolated(ctx, rows):
    from erasure.events.live import replay
    return replay(rows)


OPS = (
    Supplier("event-pupils", "erasure/events/school.py", "event-pupils", (), pupils),
    Supplier("event-genes", "mendel/event_contact.py", "event-genes", ("event-pupils",), validated),
    Supplier("event-inhibit", "volumes/event_sheet.mjs", "event-contact", ("event-genes",), lambda c, x: connect(x, False)),
    Supplier("event-swap", "volumes/event_sheet.mjs", "event-contact", ("event-genes",), lambda c, x: connect(x, True)),
    Supplier("event-replay", "erasure/events/live.py", "paired-events", ("event-contact",), isolated),
)


def totals(rows):
    return {arm:sum(x["both"] for r in rows for x in r[arm])
            for arm in ("selected", "cut", "swap", "silent", "untrained")}


def probe(plan, fresh=False):
    seeds = [29, 47] if fresh else [11]
    rows = execute(plan, seeds=seeds)["paired-events"]
    if not fresh:
        return totals(rows)
    # Regrade both replies from the raw forks rather than trusting the stored score.
    if len(rows) != 4:
        raise ValueError("Incomplete event controls")
    for row in rows:
        for arm in row.values():
            if {(r["role"], r["cue"]) for r in arm} != {(k,i) for k in ("copy","count") for i in (0,1)}:
                raise ValueError("Missing opposite cue")
            for r in arm:
                first, *long = r["forks"]
                a,b = (r["cue"],)*2 if r["role"]=="copy" else (0,1)
                if len(long)!=4 or r["both"]!=sum(first==a and x==b for x in long):
                    raise ValueError("Incorrect pair score")
        if totals([row]) != dict(selected=16, cut=12, swap=4, silent=0, untrained=16):
            raise ValueError("Event intervention mismatch")
    return dict(seeds=seeds, **totals(rows))
