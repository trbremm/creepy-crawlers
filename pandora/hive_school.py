"""Offline developmental schools. The hive receives only finished training scores."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from .dreamscape import ROOT, put, roster, worker_command

SEEDS = (5121, 5122, 5123)
FIXED = (0, 1, 2, 3, 7, 7)


def call(cmd, data):
    p = subprocess.run(cmd, input=json.dumps(data, allow_nan=False).encode(), cwd=ROOT,
                       capture_output=True, timeout=180)
    if p.returncode:
        raise RuntimeError(p.stderr.decode()[-1500:])
    return json.loads(p.stdout)


def plan(rows, review=False):
    # No checkpoint, evaluation inputs, genome or action channel in this worker.
    return call(["node", "--permission", "--allow-fs-read=pandora/hive_school.mjs",
                 "--allow-fs-read=docs/recursive-hive", "pandora/hive_school.mjs", "review" if review else "plan"],
                [{k: r[k] for k in ("mask", "places", "stalls")} for r in rows])


def room(seed, mask, prior, offset=(0, 0), passive=False, corner=False, practice=False):
    boards = roster(include_aurora=True)
    return call(worker_command(boards, "school"), dict(boards=boards, seed=seed, mask=mask,
                prior=prior, offset=offset, passive=passive, corner=corner, practice=practice))


def teach(job):
    folder, seed, arm = job
    home = folder/f"{seed}-{arm}"
    home.mkdir()
    rows, prior = [], None
    for i, fixed in enumerate(FIXED):
        choice = plan(rows) if arm == "hive" else dict(next=fixed, reason="fixed")
        mask = choice["next"]
        result = room(seed, mask, prior)
        if seed == SEEDS[0] and arm == "hive" and i == 2:
            if result != room(seed, mask, prior):
                raise ValueError("Cold restart diverged")
        prior = result["state"]
        if prior["tick"] != 180*(i+1) or prior["memory"]["alignment"]["rests"] != i+1:
            raise ValueError("Broken school continuity")
        data = json.dumps(prior, allow_nan=False)
        put(home/f"{i+1}.json", data)
        rows.append(dict(result["row"], choice=choice, checkpoint=sha256(data.encode()).hexdigest()))
        put(home/"lessons.json", json.dumps(rows, indent=2))
        print(seed, arm, i+1, mask, rows[-1]["places"], flush=True)
    return dict(seed=seed, arm=arm, lessons=rows, review=plan(rows) if arm=="hive" else None)


def evaluate(job):
    folder, seed, arm, offset = job
    prior = None
    if arm in ("fixed", "hive"):
        home = folder/f"{seed}-{arm}"
        data = (home/"6.json").read_text(encoding="utf8")
        frozen = json.loads((folder/"schools.json").read_bytes())
        school = next(t for t in frozen if t["seed"]==seed and t["arm"]==arm)
        if sha256(data.encode()).hexdigest()!=school["lessons"][-1]["checkpoint"]:
            raise ValueError("Changed final checkpoint")
        prior = json.loads(data)
    def test(corner):
        return room(seed, 7, prior, offset, arm=="passive", corner)["row"]
    return dict(seed=seed, arm=arm, offset=offset, centre=test(False), corner=test(True))


def study(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=3) as pool:
        schools = list(pool.map(teach, [(folder,s,a) for s in SEEDS for a in ("hive","fixed")]))
        put(folder/"schools.json", json.dumps(schools, indent=2))
        assess(folder, pool)


def assess(folder, pool):
    jobs = [(folder,s,a,o) for s in SEEDS for a in ("hive","fixed","newborn","passive")
            for o in [(0,0),(.027,-.019),(-.041,.033)]]
    scores = list(pool.map(evaluate, jobs))
    put(folder/"scores.json", json.dumps(scores, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    study(parser.parse_args().folder)
