"""Grow and compare fresh Aurora brains offline in Dreamscape."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mendel import aurora, lumen, lumen_release
from .dreamscape import ROOT, worker_command

GOAL = "We covered a lot of ground, time to make a new brain with all the power of the engine now"


def trial(seed, terrain, boards):
    cmd = worker_command(boards, "aurora")

    def worker(prior=None):
        data = dict(boards=boards, seed=seed, terrain=terrain, prior=prior)
        r = subprocess.run(cmd, input=json.dumps(data, allow_nan=False).encode(), cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=360)
        if r.returncode:
            raise RuntimeError(r.stderr.decode()[-1500:])
        return json.loads(r.stdout)

    prior = worker()
    result = worker(prior)
    if seed == 4811 and worker(prior) != result:
        raise ValueError("Cold restart mismatch")
    return dict(seed=seed, terrain=terrain, results=result)


def study(request, folder, verify=False):
    if request != GOAL:
        raise ValueError("This route tests the recorded Aurora goal")
    folder = Path(folder)
    if not verify:
        folder.mkdir(parents=True, exist_ok=False)

    def record(name, data):
        file = folder/(name+".json")
        if verify:
            if json.loads(file.read_bytes()) != data:
                raise ValueError("Changed "+name)
        else:
            file.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")

    record("request", dict(operation="pandora/aurora.py", request=request))
    card = aurora.write()
    record("genome", card)
    boards = dict(aurora=aurora.grow(card), lumen=lumen.grow(lumen.write()),
                  lumen_release=lumen_release.grow(lumen_release.write()))
    jobs = [(s, t) for t in (False, True) for s in range(4811, 4814)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda j: trial(*j, boards), jobs))
    record("trials", rows)
    totals = {}
    for terrain in (False, True):
        for name in rows[0]["results"]:
            group = [r["results"][name] for r in rows if r["terrain"] == terrain]
            totals[("terrain" if terrain else "level")+"-"+name] = dict(
                **{k: sum(r[k] for r in group) for k in ("places","revisits","stalls","effort")},
                escapes=sum(t is not None for r in group for t in r["escape"]))
    record("results", totals)
    return totals


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
