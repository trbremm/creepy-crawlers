"""Offline A to Z route for the reference organism and its matched controls."""
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess

from mendel import frankenbolt as dna

ROOT = dna.ROOT
OP = "pandora/shadow.py"
GOAL = "Running away from a sudden shadow (as I try to grab it from above)"
SOURCES = [OP, "pandora/shadow.mjs", "mendel/frankenbolt.py", "mendel/material.py",
           "volumes/material.py", "volumes/field_board.py", "volumes/t1_geometry.json",
           "genome/frankenbolt.json", "genome/words.json", "docs/sphero/twin.mjs",
           "docs/frankenbolt/habitat.mjs", "docs/frankenbolt/tissue.mjs"]


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def recorded():
    from . import t1, workbench
    from sphero.light import reading
    traces, report = [], []
    for key in range(7, 19):
        try:
            _, session, raw = workbench.recording(key)
            rows = [json.loads(line) for line in raw.splitlines()]
            if session.get("model") != "Sphero BOLT" or rows[-1]["event"] != "finished":
                raise ValueError("Incomplete or different body")
            samples = [r for r in rows if r["event"] == "sample"]
            frames = t1.sense(rows)
            saved = [dict(t=f["t"], velocity=f["velocity"], acceleration=f["acceleration"],
                          light=reading(r["raw"])) for f, r in zip(frames, samples, strict=True)]
            light = [f["light"] for f in saved if f["light"] is not None]
            intervals = [b["t"]-a["t"] for a,b in zip(saved, saved[1:])]
            if not light or not intervals:
                raise ValueError("Missing light or timing")
            report.append(dict(id=key, sha256=hashlib.sha256(raw).hexdigest(),
                               samples=len(saved), missing=len(saved)-len(light),
                               light=[min(light),max(light)], dt_ms=[1000*v for v in
                               (min(intervals),median(intervals),max(intervals))],
                               peak_mm=max(f["radius_mm"] for f in frames),
                               peak_request=max(f["previous"]["speed"] for f in frames),
                               peak_mm_s=max(f["speed_mm_s"] for f in frames)))
            traces.append(dict(id=key, samples=saved))
        except (ValueError, KeyError, OSError, IndexError) as exc:
            report.append(dict(id=key, unavailable=type(exc).__name__))
    return traces, report


def node(**payload):
    return json.loads(subprocess.run(["node", "--permission", "--allow-fs-read=docs/frankenbolt",
                      "--allow-fs-read=docs/sphero", "--allow-fs-read=pandora/shadow.mjs",
                      "pandora/shadow.mjs"], cwd=ROOT, check=True,
                      input=json.dumps(payload, allow_nan=False).encode(), stdout=subprocess.PIPE).stdout)


def build(traces):
    dna.check()
    cards = [dna.write(), dna.write(eligibility_ms=120)]
    boards = [dna.grow(card) for card in cards]
    lab = json.loads((ROOT/"docs/frankenbolt/newborn.json").read_bytes())
    if lab != boards[0]:
        raise ValueError("Lab anatomy drift")
    result = node(boards=boards, traces=traces)
    saved = result["checkpoint"]["0.9-paired"]
    if node(boards=boards[:1], operation="resume", saved=saved) != result["restart"]:
        raise ValueError("Disconnected restart differs")
    result["sources"] = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in SOURCES}
    result["lineage"] = [dict(genome=digest(c), anatomy=digest(b), inherited=dna.say_back(b))
                         for c,b in zip(cards,boards)]
    result["cannot_say"] = ["adaptive topology", "hand identity or direction", "arbitrary sensor anatomy"]
    result["missing"] = ["physical shadow encounters", "autonomous structural growth",
                         "volume-originated capability requests"]
    if not result["summary"]["0.9-10"]["threshold"]:
        result["missing"].append("selective anticipatory clearance")
    return result, boards


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def grow(request, folder):
    if request != GOAL:
        raise ValueError(f"The agreed shadow test is scoped to {GOAL!r}")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    save(folder/"request.json", dict(operation=OP, request=request, agreed_test=GOAL,
         body="Frankenbolt", need="retain mobility", source="validated Mendel recipes",
         constraints=["simulation only", "no hive at runtime", "saved T1 replay separate"]))
    traces, report = recorded()
    save(folder/"replay.json", dict(traces=traces, report=report))
    result, boards = build(traces)
    save(folder/"boards.json", boards)
    save(folder/"evidence.json", result)
    return dict(folder=str(folder), result=result["summary"]["0.9-10"], missing=result["missing"])


def verify(folder):
    folder = Path(folder)
    if json.loads((folder/"request.json").read_bytes())["request"] != GOAL:
        raise ValueError("Different goal")
    stored = json.loads((folder/"replay.json").read_bytes())
    traces, report = recorded()
    if traces and stored != dict(traces=traces, report=report):
        raise ValueError("Replay differs from saved sessions")
    expected, boards = build(stored["traces"])
    for filename, obj in (("boards.json", boards), ("evidence.json", expected)):
        if json.loads((folder/filename).read_bytes()) != obj:
            raise ValueError("Changed "+filename)
    return dict(reproduced=True, restart=expected["restart"], missing=expected["missing"])
