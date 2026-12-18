"""Offline growth and counterfactual tests for the paired Yang lineage."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from statistics import mean
import subprocess

from mendel import yang_dream as genes
from .partner_thump_memory import CORE, read
from .roam import ROOT, digest, load, reconnect, save
from .seam_births import core_command

GOAL = "Let's do that. Give Yang dreams and try it in simulation first"
CYCLE_GOAL = "Do that, and add that as a regular part of Dreamscape"
MODES = ("none", "uniform", "priority", "cycle")
FILES = ("pandora/yang_dream.mjs", "volumes/yang_dream.mjs", "pandora/yang_lamp_worlds.mjs",
         "pandora/prism_arena.mjs", "docs/sphero/twin.mjs")


def run(board, state, seed, mode, long):
    cmd = core_command(CORE)
    cmd[2:2] = ["--allow-fs-read="+f for f in FILES]
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Unexpected worker")
    cmd[-1] = prefix + """
import {trial} from './pandora/yang_dream.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=trial(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    data = dict(board=board, state=state, seed=seed, mode=mode, long=long)
    raw = json.dumps(data, allow_nan=False).encode()
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=raw))


def starting():
    board = genes.grow(genes.write())
    checkpoint = os.environ.get("YANG_DREAM_CHECKPOINT")
    if checkpoint is None:
        return board, None
    parent, state = read(Path(checkpoint), "yang")
    if {k:v for k,v in board.items() if k != "sleep"} != parent:
        raise ValueError("Unexpected parent")
    return board, reconnect(state)


def study(request, folder, verify=False):
    if request not in (GOAL, CYCLE_GOAL):
        raise ValueError("Unexpected goal")
    board, state = starting()
    root = Path(folder)
    if not verify:
        root.mkdir(parents=True, exist_ok=False)

    def record(name, value):
        path = root/(name+".json")
        if verify:
            if load(path) != value:
                raise ValueError("Mismatch "+name)
        else:
            save(path, value)

    files = [x.split("=", 1)[1] for x in core_command(CORE) if x.startswith("--allow-fs-read=")]
    files += [*FILES, "pandora/rings.mjs", "mendel/yang_dream.py", "pandora/yang_dream.py"]
    record("request", dict(operation="pandora/yang_dream.py", request=request, hardware=False,
                           seeds=list(range(8)), long_seeds=[0,1,2], parent=digest(state),
                           start="fresh" if state is None else "checkpoint",
                           source=digest([(f,(ROOT/f).read_text(encoding="utf-8-sig"))
                                          for f in sorted(set(files))])))
    record("genome", genes.write())

    def one(pair):
        seed, mode = pair
        row = run(board, state, seed, mode, seed < 3)
        record(f"{seed}-{mode}", row)
        return row

    pairs = [(i, m) for i in [3,4,5,6,7,0,1,2] for m in MODES]
    with ThreadPoolExecutor(4) as pool:
        rows = dict(zip(pairs, pool.map(one, pairs)))
    scores = {}
    for mode in MODES:
        arm = [rows[i, mode] for i in range(8)]
        scores[mode] = dict(fixed=mean(r["fixed"] for r in arm))
        for key in arm[0]["tests"]:
            group = [r["tests"][key] for r in arm if key in r["tests"]]
            scores[mode][key] = {k:mean(x[k] for x in group) for k in ("error","cm","hits","peak")}
    record("scores", scores)
    return scores


def grow(request, folder):
    return study(request, folder)


def verify(folder):
    return study(load(Path(folder)/"request.json")["request"], folder, True)
