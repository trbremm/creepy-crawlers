"""Read the same compressed three edits twice. External examiner only."""
import json
from pathlib import Path
import random
import subprocess
from .contact_lab import SEEDS
from .seam_school import ROOT, cases, dna, session

LAB = ROOT / "ouroboros/reread"


def split(seed):
    rows = cases(3)
    random.Random(seed+31800).shuffle(rows)
    for r in rows:
        r["observations"][0] *= 2
    return rows[:192], rows[192:]


def fit(seed, bank, flip=False):
    gene = dna.reread(seed, bank)
    lessons = [dict(reset=True, observations=r["observations"], count=1, hold=True,
                    labels=[[v ^ int(flip) for a in r["answers"] for v in a]])
               for r in split(seed)[0]]
    lessons.append(dict(reset=True, observations=[], count=0))
    result = session(gene, lessons, mode="dense")
    assert len(result["changes"]) == 1 and "practice" not in result["saved"]
    return result["saved"]


def worker(packet):
    js = "pandora/reread.mjs"
    modules = [js, "volumes/return_seams.mjs", "volumes/voice.mjs"]
    cmd = ["node", "--permission", *["--allow-fs-read="+m for m in modules], js]
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, timeout=180,
                         input=json.dumps(packet, allow_nan=False).encode()))


def test(pupil, rows):
    packet = dict(board=dna.grow(pupil["gene"]), links=pupil["links"], protect=pupil.get("protect", False),
                  streams=[r["observations"] for r in rows])
    replies = worker(packet)
    def grade(idx):
        totals = dict(trials=len(rows), prefix=0, same=0, intact=0, first=0, silent=0,
                      again=0, restart=0, cut=0, opposite=0, complete=0)
        for row, pair in zip(rows, replies, strict=True):
            want = sum(row["answers"], [])
            t = pair[idx]
            for k in ("prefix","same","intact"):
                totals[k] += t[k]
            for k in ("first","silent","again","restart","cut"):
                totals[k] += t[k] == want
            totals["opposite"] += t["first"] == [1-v for v in want]
            totals["complete"] += (t["prefix"] and t["same"] and t["intact"]
                                  and t["first"] == t["silent"] == t["again"] == t["restart"] == want)
        return totals
    return dict(protected=grade(0), erode=grade(1))


def run(folder, seeds=SEEDS):
    folder.mkdir(parents=True, exist_ok=True)
    results = {}
    for bank, flip in [("grid",False), ("nine",False), ("nine",True)]:
        arm = "flip" if flip else bank
        results[arm] = {}
        for seed in seeds:
            pupil = fit(seed, bank, flip)
            if not flip:
                with (folder/f"{seed}-{arm}.json").open("x") as f:
                    json.dump(pupil, f, separators=(",",":"))
            score = test(dict(pupil, protect=True), split(seed)[1])
            results[arm][str(seed)] = score
            print(arm, seed, score["protected"]["complete"], score["protected"]["opposite"],
                  score["erode"]["first"], flush=True)
    with (folder/"report.json").open("x") as f:
        json.dump(results, f, indent=2)
    return results


if __name__ == "__main__":
    import sys
    run(Path(sys.argv[1]))
