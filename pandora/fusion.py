"""Reproduce the staged Voice join offline."""
import json
import subprocess
from pathlib import Path
from mendel import fusion

ROOT = Path(__file__).resolve().parents[1]
GOAL = "I imagine that we will need to learn how to slowly merge brains. Let's go bottom up for this. Merge mini volumes, then their combination etc. And we will learn the lessons of this bottom up integration approach. The Council should help you on the way"
BOUNDARY = "I think their environment boundaries and access (senses) should grown in tanden like a perfect complimentary homomography"


def study(request, out, replay=False):
    if request != GOAL:
        raise ValueError("Unexpected goal")
    out = Path(out)
    if not replay:
        out.mkdir(parents=True, exist_ok=False)
    def record(name, value):
        path = out / (name+".json")
        if replay:
            if json.loads(path.read_bytes()) != value:
                raise ValueError("Changed "+name)
        else:
            path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n", encoding="utf8")
    record("request", dict(operation="pandora/fusion.py", request=request, followup=BOUNDARY))
    def worker(**opts):
        cmd = ["node", "--permission", "--allow-fs-read=pandora/fusion.mjs",
               "--allow-fs-read=volumes/voice.mjs", "pandora/fusion.mjs"]
        return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=100,
            input=json.dumps(dict(stages=stages, **opts), allow_nan=False).encode()))
    summary = {}
    for face in ("square", "ring"):
        card = fusion.write(face)
        stages = fusion.grow(card)
        record(face, card)
        clock = {}
        for seed in (11, 29, 47):
            run = worker(seed=seed, clock=clock)
            rows = run["results"]
            if rows[-1] != worker(resume=run["state"], clock=run["clock"]):
                raise ValueError("Restart drift")
            if seed == 11:
                clock = run["clock"]
                clock["4"] = rows[-1]["clock"]
                clock.update({"wait"+str(x["wait"]):x["tick"] for x in rows[-1]["settle"]})
            elif (any(r["clock"] != clock[str(r["n"])] for r in rows) or
                  any(x["tick"] != clock["wait"+str(x["wait"])] for x in rows[-1]["settle"])):
                raise ValueError("Clock drift")
            name = face+str(seed)
            record(name, rows)
            summary[name] = [r["matched"] for r in rows]
    return summary


def grow(request, out):
    return study(request, out)


def verify(folder):
    return study(GOAL, folder, True)
