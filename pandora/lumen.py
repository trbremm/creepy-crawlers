"""Grow and compare Lumen in paired rolling twins, entirely offline."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

from mendel import lumen
from .spark_adaptive import ROOT, core_command, digest, load, save

GOAL = "Let's make the best frankenbolt brain ever with all the findings today"
SEEDS = tuple(range(3701, 3709))
PILOT = (3601, 3602, 3603, 3604)


def command():
    cmd = core_command("lumen")
    cmd[2:2] = ["--allow-fs-read=pandora/lumen.mjs", "--allow-fs-read=docs/sphero/twin.mjs"]
    start, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Offline worker missing")
    cmd[-1] = start + """
import {trial} from './pandora/lumen.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=trial(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    return cmd


def run(board, **opts):
    data = json.dumps(dict(board=board, **opts), allow_nan=False).encode()
    return json.loads(subprocess.check_output(command(), cwd=ROOT, input=data))


def summarize(rows):
    return {m: {k: mean(r[k] for r in rows if r["mode"] == m)
                for k in ("stalls", "longest", "places", "travel", "motor", "dragError", "escaped")}
            for m in sorted(set(r["mode"] for r in rows))}


def study(request, folder, check=False):
    if request != GOAL:
        raise ValueError("Unexpected goal")
    root = Path(folder)
    if not check:
        root.mkdir(parents=True)

    def record(name, value):
        path = root / (name + ".json")
        if check:
            if load(path) != value:
                raise ValueError("Replay mismatch " + name)
        else:
            save(path, value)

    card = lumen.write()
    board = lumen.grow(card)
    files = [s.split("=", 1)[1] for s in command() if s.startswith("--allow-fs-read=")]
    files += ["pandora/lumen.py", "mendel/lumen.py", "mendel/spark_ii1.py", "mendel/spark_ii.py"]
    record("request", dict(operation="pandora/lumen.py", request=request,
        body="Frankenbolt", hardware=False, seeds=list(SEEDS), pilot=list(PILOT), board=digest(board),
        source=digest([command()[-1]]+[(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome", card)
    record("wide", lumen.write(True))
    wide = lumen.grow(lumen.write(True))

    def job(args):
        seed, opened = args
        rows = []
        budget = None
        modes = ["lumen", "parent", "sparkII", "matched", "noCuriosity", "fixed", "wide"]
        for mode in modes:
            row = run(wide if mode == "wide" else board, seed=seed, mode=mode, open=opened,
                      budget=budget if mode == "matched" else None)
            if mode == "lumen":
                budget = [m for m, _ in row["commands"]]
            if mode == "matched":
                row["matchedTicks"] = sum(x[0] == y for x,y in zip(row["commands"], budget))
            if "restart" in row:
                restart = row.pop("restart")
                if run(board, restart=restart) != restart["expected"]:
                    raise ValueError("Fresh worker did not reproduce second half")
                row["restartHashes"] = restart["expected"]
            if seed != SEEDS[0]:
                del row["commands"]
            rows.append(row)
        return rows

    with ThreadPoolExecutor(max_workers=4) as pool:
        groups = pool.map(job, [(s, o) for o in (False, True) for s in SEEDS])
        rows = [r for group in groups for r in group]
    record("lives", rows)
    report = {name: summarize([r for r in rows if r["open"] == opened])
              for name, opened in (("corner", False), ("open", True))}
    record("results", report)
    return report


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
