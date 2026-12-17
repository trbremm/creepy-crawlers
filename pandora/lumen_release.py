"""Paired replay and fresh trials using the unchanged Lumen twin."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess

from mendel import lumen_release as gene
from . import lumen
from .lumen import ROOT, core_command, digest, load, save, summarize

GOAL = "Let's do that. Let Lumen forget resistance faster once he starts moving again and see if we can get his curiosity back without losing his ability to escape."
FRESH = tuple(range(3801, 3809))


def command():
    cmd = core_command("lumen_release")
    cmd[2:2] = ["--allow-fs-read=pandora/lumen.mjs", "--allow-fs-read=docs/sphero/twin.mjs"]
    start, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Missing offline worker")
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

    card = gene.write()
    board = gene.grow(card)
    parent = gene.lumen.grow(card["parent"])
    archive = load(ROOT / "frankenbolt-lumen/lives.json")
    files = [s.split("=", 1)[1] for s in command() if s.startswith("--allow-fs-read=")]
    files += ["pandora/lumen_release.py", "mendel/lumen_release.py", "pandora/lumen.py", "mendel/lumen.py"]
    record("request", dict(operation="pandora/lumen_release.py", request=request,
        body="Frankenbolt", hardware=False, seeds=list(FRESH), board=digest(board),
        archive=digest(archive), source=digest([command()[-1], lumen.command()[-1]]+
            [(ROOT/f).read_text(encoding="utf-8-sig") for f in sorted(set(files))])))
    record("genome", card)

    def job(args):
        seed, opened = args
        opts = dict(seed=seed, open=opened)
        candidate = run(board, mode="lumen", **opts)
        candidate["mode"] = "release"
        if "restart" in candidate:
            restart = candidate.pop("restart")
            if run(board, restart=restart) != restart["expected"]:
                raise ValueError("Midpoint replay diverged")
            candidate["restartHashes"] = restart["expected"]
        if seed in lumen.SEEDS:
            return [candidate] + [r.copy() for r in archive if r["seed"] == seed
                                  and not r["open"] and r["mode"] in ("lumen", "parent")]
        budget = [m for m, _ in candidate["commands"]]
        rows = [candidate, lumen.run(parent, mode="lumen", **opts),
                lumen.run(parent, mode="parent", **opts)]
        if not opened:
            matched = lumen.run(parent, mode="lumen", budget=budget, **opts)
            matched["mode"] = "matched"
            matched["matchedTicks"] = sum(x[0] == y for x,y in zip(matched["commands"], budget))
            rows.extend([matched, run(board, mode="noCuriosity", **opts)])
        return rows

    results = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name, seeds, opened in (("earlier", lumen.SEEDS, False),
                                    ("corner", FRESH, False), ("open", FRESH[:4], True)):
            groups = pool.map(job, [(s, opened) for s in seeds])
            rows = [r for group in groups for r in group]
            for row in rows:
                if row["seed"] != seeds[0]:
                    row.pop("commands", None)
            record(name, rows)
            results[name] = summarize(rows)
    record("results", results)
    return results


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(GOAL, folder, True)
