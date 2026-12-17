"""Grow, school, restart and grade Escher locally. Run from repository root."""
import argparse
import json
import random
import subprocess
from pathlib import Path

from mendel import cajal, escher
from escher.records import panel
from .cajal_school import ROOT, WORKER, SEEDS, digest

GOAL = ["Do you think that the hive and the genome could create Escher to illustrate figures? (the cards for the experiments on the website)",
        "Create an Escher thread to join a new thread Group of: Artists. And tell it to build the local Escher"]
FILES = ["pandora/escher_school.mjs", "volumes/chomsky.mjs", "volumes/voice.mjs"]
CELLS = [(x,y) for x in range(4) for y in range(4)]


def school(seed):
    rng = random.Random(seed)
    trials = []
    for _ in range(24):
        trials.extend((x,y,4*x+y) for x,y in rng.sample(CELLS, len(CELLS)))
    return trials


def offline(board, jobs):
    escher.say_back(board)
    script = WORKER.replace("pandora/cajal_school.mjs", FILES[0])
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES],
           "--input-type=module", "-e", script]
    out = json.loads(subprocess.check_output(cmd, cwd=ROOT, env=node_env(),
                     input=cajal.canonical(dict(board=board, jobs=jobs)).encode()))
    if out["attempts"] or len(out["results"]) != len(jobs):
        raise ValueError("Offline session failed")
    return out["results"]


def node_env():
    import os
    return {k: os.environ[k] for k in ("PATH","SystemRoot") if k in os.environ}


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n", encoding="utf8", newline="\n")


def score(actions, records):
    offset = exact = visible = right = 0
    for r in records:
        bins = r["bins"]
        marks = [list(divmod(a,4)) for a in actions[offset:offset+len(bins)]]
        offset += len(bins)
        exact += marks == bins
        right += sum(a == b for a,b in zip(marks,bins,strict=True))
        visible += marks == bins and any(x != y for x,y in marks)
    assert offset == len(actions)
    return dict(ticks=right, cards=exact, visible_exact=visible)


def controls(board, taught, trials):
    mid = len(trials)//2
    half, founder = offline(board,[dict(lessons=trials[:mid]),dict(exam=CELLS)])
    reset = dict(taught["state"], weights=founder["state"]["weights"])
    erased, = offline(board,[dict(saved=reset, exam=CELLS)])
    assert erased["actions"] == founder["actions"]
    cuts = [{}, {"erase":True}, {"split":True}, {"muteMotor":True}, {}]
    resumed, *runs = offline(board,[
        dict(saved=half["state"], lessons=trials[mid:]),
        *(dict(saved=taught["state"], probe=dict(inputs=CELLS,cut=cut)) for cut in cuts)])
    if (resumed["state"] != taught["state"] or
            half["choices"]+resumed["choices"] != taught["choices"]):
        raise ValueError("Interrupted practice diverged")
    assert all(r["state"] == taught["state"] for r in runs)
    assert runs[0] == runs[-1]
    return dict(continued=True, reset_matches_founder=True, founder=founder["actions"], probes=[
        dict(cut=cut, actions=[f["action"] for f in r["fields"]],
             example_2_1=r["fields"][9]) for cut,r in zip(cuts,runs,strict=True)])


def build(out):
    from escher.draw import render
    out.mkdir(parents=True, exist_ok=True)
    records = list(panel())
    assert len(records) == 20
    exam = [pair for r in records for pair in r["bins"]]
    report = dict(goal=GOAL, records=digest(records), distinct=len(set(map(tuple,exam))),
                  total=len(exam), copy_first=score([5*x for x,y in exam],records),
                  direct=score([4*x+y for x,y in exam],records), pupils=[])
    for seed in SEEDS:
        gene = escher.write(seed)
        board = escher.grow(gene)
        job = dict(lessons=school(seed), exam=exam)
        taught, frozen = offline(board,[job,dict(job,freeze=True)])
        file = out/f"{seed}.json"
        dump(file, dict(genome=gene, state=taught["state"]))
        saved = json.loads(file.read_bytes())
        again, swapped, alphabet = offline(escher.grow(saved["genome"]),[
            dict(saved=saved["state"],exam=inputs)
            for inputs in (exam, [p[::-1] for p in exam], CELLS)])
        if any(r["state"] != taught["state"] for r in (again, swapped, alphabet)) or again["actions"] != taught["actions"]:
            raise ValueError("Restart or read-only exam drift")
        actions = again["actions"]
        report["pupils"].append(dict(seed=seed, checkpoint=digest(saved),
            controls=controls(board,taught,job["lessons"]),
            learned=score(actions,records), frozen=score(frozen["actions"],records),
            reversed_inputs=score(swapped["actions"],records), alphabet=alphabet["actions"],
            first16=taught["choices"][:16], restart=True))
        if seed == SEEDS[0]:
            start = 0
            for r in records:
                n = len(r["bins"])
                r["actions"] = actions[start:start+n]
                start += n
            render(records,out)
            dump(out/"panel.json",records)
            for r in records:
                del r["actions"]
    dump(out/"scores.json",report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("escher/results"))
    print(json.dumps(build(parser.parse_args().out),indent=2))
