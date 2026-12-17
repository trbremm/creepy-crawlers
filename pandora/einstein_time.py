"""Local Einstein. Run python -m pandora einstein 0 read 1 route."""
import json
import subprocess

from mendel import cajal, chomsky
from .cajal_school import ROOT, WORKER, digest

HOME = ROOT / "einstein/time"
EVENTS = ("0", "1", "read", "route", "wait")
FILES = ("pandora/einstein_time.mjs", "volumes/chomsky.mjs", "volumes/voice.mjs")


def encode(events):
    if (not events or events[0] not in ("0", "1") or events.count("route") != 1
            or "read" not in events[:events.index("route")]):
        raise ValueError("Start with 0 or 1, read at least once before one route")
    return [EVENTS.index(e) for e in events]


def replay(board, jobs):
    chomsky.say_back(board)
    script = WORKER.replace("pandora/cajal_school.mjs", FILES[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
           "--input-type=module", "-e", script]
    out = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=cajal.canonical(
        dict(board=board, jobs=jobs)).encode()))
    if out["attempts"] or len(out["results"]) != len(jobs):
        raise ValueError("Invalid offline session")
    return out["results"]


def report(state):
    if state not in range(4, 8):
        return None
    return (state >> 1 & 1, state & 1)


def predict(events, seed=11):
    events = events or ["0", "read", "1", "route"]
    codes = encode(events)
    board = chomsky.grow(chomsky.write(seed))
    card = json.loads((HOME / f"{seed}.json").read_bytes())
    if digest(board) != card["board"] or digest(card["saved"]) != card["digest"]:
        raise ValueError("Board or checkpoint drift")
    (trace,), = replay(board, [dict(saved=card["saved"], histories=[codes])])
    pair = report(trace[-1])
    if pair is None or any(x >= 8 for x in trace):
        raise ValueError("Pupil returned an unrecognized state")
    return dict(seed=seed, current_selector=pair[0], next_selector=pair[1],
                events=events, motors=trace)
