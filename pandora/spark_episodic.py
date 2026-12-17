"""Offline Yin memory comparison through Pandora's Frankenbolt route."""
import json
import subprocess
from pathlib import Path
from statistics import mean

from mendel import spark_episodic as gene
from .spark_adaptive import ROOT, core_command, digest, load, save

GOAL = "Give him long-term episodic memory. Try it in simulation first"
SEEDS = (2801, 2802, 2803)


def command():
    cmd = core_command("spark_adaptive")
    cmd[2:2] = ["--allow-fs-read="+f for f in (
        "volumes/spark_episodic.mjs", "pandora/spark_episodic.mjs", "docs/sphero/twin.mjs")]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep or "dream:core.dream" not in prefix:
        raise ValueError("Missing offline links")
    cmd[-1] = prefix.replace("volumes/spark_adaptive.mjs", "volumes/spark_episodic.mjs") + """
import {school,life,resume} from './pandora/spark_episodic.mjs';
for await(const line of createInterface({input:process.stdin})){
  const {board,seed,state}=JSON.parse(line);
  const result=state?resume(grow,board,state,seed):{school:school(board,seed),...life(grow,board,seed)};
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    return cmd


def run(board, seed, state=None):
    raw = json.dumps(dict(board=board, seed=seed, state=state), allow_nan=False).encode()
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
    files += ["pandora/spark_episodic.py", "mendel/spark_episodic.py", "mendel/spark_adaptive.py"]
    record("request", dict(operation="pandora/spark_episodic.py", request=request,
        body="Frankenbolt", hardware=False, seeds=list(SEEDS), board=digest(board),
        source=digest([command()[-1]]+[(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome", card)
    rows = []
    for seed in SEEDS:
        row = run(board, seed)
        state = row.pop("state")
        if run(board, seed, state) != row["probe"]:
            raise ValueError("Restart mismatch")
        row["checkpoint"] = digest(state)
        rows.append(row)
    record("trials", rows)
    report = dict(restart=True, hardware=False, changed=sum(r["probe"]["changed"] for r in rows))
    for mode in ("none", "priority", "uniform", "lifetime"):
        report[mode] = {k:mean(r["school"]["tests"][mode][k] for r in rows)
                        for k in ("early", "recent", "unseen")}
    record("results", report)
    return report


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
