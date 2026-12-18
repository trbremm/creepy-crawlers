"""Paired counterfactual simulation of Yang's rear lamp. No radio or hardware."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
from statistics import mean, correlation
import subprocess

from .partner_thump_memory import read, CORE
from .roam import ROOT, reconnect
from .seam_births import core_command


def simulate(board, state, seed, probe=None):
    cmd = core_command(CORE)
    files = ("pandora/yang_lamp_worlds.mjs", "pandora/prism_arena.mjs", "docs/sphero/twin.mjs")
    cmd[2:2] = ["--allow-fs-read="+f for f in files]
    if probe:
        cmd.insert(2, "--allow-fs-read=pandora/yang_retention.mjs")
    prefix, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Unexpected worker")
    cmd[-1] = prefix + """
import {simulate} from './pandora/yang_lamp_worlds.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=simulate(grow,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result));
}
"""
    if probe:
        cmd[-1] = cmd[-1].replace("./pandora/yang_lamp_worlds.mjs", "./pandora/yang_retention.mjs")
    data = json.dumps(dict(board=board, state=state, seed=seed, probe=probe)).encode()
    return json.loads(subprocess.check_output(cmd, cwd=ROOT, input=data))


def summarize(runs):
    for arm in runs[0]:
        windows = [r[arm] for r in runs]
        writes = [[s for s in w if s["write"]] for w in windows]
        points = sum(writes, [])
        print(arm, "first error, mean error, first blue, mean blue, mean peak, cm, mean speed",
              *[round(x, 5) for x in (
                  mean(w[0]["error"] for w in windows),
                  mean(s["error"] for w in windows for s in w),
                  mean(w[0]["blue"] for w in writes), mean(s["blue"] for s in points),
                  mean(max(s["blue"] for s in w) for w in writes),
                  mean(w[-1]["progress"] for w in windows),
                  mean(s["speed"] for w in windows for s in w))])
        print("peaks", [max(s["blue"] for s in w) for w in writes])
        for field in ("error", "atlas"):
            print(field, "write correlation", round(correlation(
                [s[field] for s in points], [s["blue"] for s in points]), 3))
        if arm == "open":
            turns = [s for s in points if s["turn"] >= 30]
            print("open turns >=30 deg, count and blue", len(turns), [s["blue"] for s in turns])
            print("max turns", [round(max(s["turn"] for s in w)) for w in windows])
    def peak(w):
        return max(s["blue"] for s in w if s["write"])

    for a, b in [("first", "open"), ("slip", "open"), ("repeat", "aged"), ("removed", "clear")]:
        print(a, b, "peak differences", [peak(r[a])-peak(r[b]) for r in runs])
        pairs = [(x, y) for r in runs for x, y in zip(r[a], r[b]) if x["write"]]
        def diff(key):
            return [x[key]-y[key] for x, y in pairs]
        print("matched slot correlations controlling for turn change")
        turn = diff("turn")
        def residual(key):
            from statistics import linear_regression
            v = diff(key)
            slope, intercept = linear_regression(turn, v)
            return [y-intercept-slope*x for x, y in zip(turn, v)]
        for field in ("error", "atlas"):
            print(field, round(correlation(residual("blue"), residual(field)), 3))
        for key in ("blue", "error"):
            def avg(w):
                return mean(s[key] for s in w if key != "blue" or s["write"])
            d = [avg(r[a])-avg(r[b]) for r in runs]
            print(a, b, key, "paired differences", [round(x, 5) for x in d])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    board, state = read(args.checkpoint, "yang")
    with ThreadPoolExecutor(3) as pool:
        runs = list(pool.map(lambda i: simulate(board, reconnect(state), i), range(8)))
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(runs, f, allow_nan=False)
    summarize(runs)
