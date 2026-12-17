"""Offline Yin alignment tests. No Bluetooth or decision service."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from statistics import mean
import subprocess

from mendel import spark_ii1 as gene
from .spark_adaptive import ROOT, core_command, digest, load, save

GOAL = "Let's do that. Give Yin Spark II.1 and try it in simulation first"
SEEDS = (3301, 3328, 3343, 3364)
PILOT = (3217, 3232, 3259, 3288)


def command():
    cmd = core_command("spark_ii1")
    cmd[2:2] = ["--allow-fs-read="+f for f in ("pandora/spark_ii1.mjs", "docs/sphero/twin.mjs")]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "dream:core.dream" not in prefix:
        raise ValueError("Missing offline links")
    cmd[-1] = prefix + """
import {bench,replay,live,restart} from './pandora/spark_ii1.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,mode,state,open,packets,initial,noise}=JSON.parse(line);
  const out=packets?replay(board,packets):state?restart(grow,board,state):
    mode?live(grow,board,seed,mode,open,initial):bench(board,seed,noise);
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(out));
}
"""
    return cmd


def run(board, **opts):
    data = json.dumps(dict(board=board, **opts), allow_nan=False).encode()
    return json.loads(subprocess.check_output(command(), cwd=ROOT, input=data))


def study(request, folder, check=False):
    if request != GOAL:
        raise ValueError("Unexpected goal")
    root = Path(folder)
    if not check:
        root.mkdir(parents=True)

    def record(name, value):
        path = root / (name+".json")
        if check:
            if load(path) != value:
                raise ValueError("Replay mismatch "+name)
        else:
            save(path, value)

    card = gene.write()
    board = gene.grow(card)
    files = [s.split("=", 1)[1] for s in command() if s.startswith("--allow-fs-read=")]
    files += ["pandora/spark_ii1.py", "mendel/spark_ii1.py", "mendel/spark_ii.py"]
    record("request", dict(operation="pandora/spark_ii1.py", request=request,
        body="Frankenbolt", hardware=False, seeds=list(SEEDS), pilot=list(PILOT), board=digest(board),
        source=digest([command()[-1]]+[(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome", card)

    def job(args):
        seed, mode, opened = args
        row = run(board, seed=seed, mode=mode, open=opened)
        if "state" in row:
            state = row.pop("state")
            row["rest"] = run(board, state=state)
            if row["rest"] != run(board, state=state):
                raise ValueError("Rest restart mismatch")
        return row

    jobs = [(s, m, o) for s in SEEDS for o in (False, True) for m in ("sparkII", "full")]
    with ThreadPoolExecutor(max_workers=3) as pool:
        record("pilot", list(pool.map(lambda s: run(board, seed=s), PILOT)))
        controls = list(pool.map(lambda s: run(board, seed=s), SEEDS))
        record("controls", controls)
        record("noise", list(pool.map(lambda s: run(board, seed=s, noise=.025), SEEDS)))
        rows = list(pool.map(job, jobs))
    record("lives", rows)
    report = {}
    for mode in ("sparkII","full"):
        report[mode] = {k:mean(r[k] for r in rows if r["mode"]==mode)
                        for k in ("stalls","drift","motor","places","travel","dragError")}
    record("results", report)
    return report


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
