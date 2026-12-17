"""Offline developmental comparisons for Spark II."""
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from pathlib import Path
from statistics import mean

from mendel import spark_ii as gene
from .spark_adaptive import ROOT, core_command, digest, load, save

GOAL = "Let's do that. Give Yin Spark II and try it in simulation first"
SEEDS = (2911, 2927, 2942)
MODES = ("spark", "sparkII", "noCuriosity", "noResistance", "flatGain", "noError")


def command():
    cmd = core_command("spark_adaptive")
    cmd[2:2] = ["--allow-fs-read="+f for f in (
        "volumes/spark_episodic.mjs", "volumes/spark_ii.mjs",
        "pandora/spark_ii.mjs", "docs/sphero/twin.mjs")]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "dream:core.dream" not in prefix:
        raise ValueError("Missing offline links")
    cmd[-1] = prefix.replace("volumes/spark_adaptive.mjs", "volumes/spark_ii.mjs") + """
import {trial,check} from './pandora/spark_ii.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,mode,state,steps,arena}=JSON.parse(line);
  const result=state?check(grow,board,state):trial(grow,board,seed,mode,steps,arena);
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    return cmd


def run(board, **kwargs):
    raw = json.dumps(dict(board=board, **kwargs), allow_nan=False).encode()
    return json.loads(subprocess.check_output(command(), cwd=ROOT, input=raw))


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
    files += ["pandora/spark_ii.py", "mendel/spark_ii.py", "mendel/spark_episodic.py"]
    record("request", dict(operation="pandora/spark_ii.py", request=request,
        body="Frankenbolt", hardware=False, seeds=list(SEEDS), transferSeeds=[2953,2969,2982], board=digest(board),
        source=digest([command()[-1]]+[(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome", card)
    def job(args):
        seed, mode, arena = args
        row = run(board, seed=seed, mode=mode, steps=192, arena=arena)
        if mode == "sparkII":
            state = row.pop("state")
            if run(board, state=state) != row["probe"]:
                raise ValueError("Restart mismatch")
        return row

    jobs = [(s, m, "lower") for s in SEEDS for m in MODES]
    transfer = [(s, m, arena) for s in (2953, 2969, 2982)
                for arena in ("upper", "side", "open") for m in ("spark", "sparkII", "noCuriosity")]
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(job, jobs))
        tests = list(pool.map(job, transfer))
    record("transfer", tests)
    record("trials", rows)
    report = dict(restart=True, hardware=False)
    for mode in MODES:
        report[mode] = {k:mean(r[k] for r in rows if r["mode"] == mode)
                        for k in ("escaped","places","stalls","longest","travel","dragError","motor","drift","probeError","blank")}
    record("results", report)
    return report


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
