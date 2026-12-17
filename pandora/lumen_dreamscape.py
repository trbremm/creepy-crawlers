"""A single Lumen guest in the pinned Dreamscape rolling rooms."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from mendel import lumen
from .lumen import ROOT, load, core_command

SOURCE = "4136911fbb1d4bb0a8b1f5e1c9cd6971da9a627a"
LANE_SHA256 = "858c51d11055105932bde3e77e50c416a670b4a97cb105f9f08befc6dc5176bc"


def command():
    # The rolling lane from SOURCE, also available in shallow checkouts.
    lane = (ROOT / "frankenbolt-lumen/planar.mjs").read_text(encoding="utf8")
    if hashlib.sha256(lane.encode()).hexdigest() != LANE_SHA256:
        raise ValueError("Unexpected Dreamscape rolling lane")
    cmd = core_command("lumen")
    cmd[2:2] = ["--allow-fs-read=docs/sphero/twin.mjs", "--allow-fs-read=pandora/lumen_dreamscape.mjs"]
    start, sep, _ = cmd[-1].partition("for await(const line")
    if not sep:
        raise ValueError("Worker missing")
    cmd[-1] = start + "import {createTwin} from './docs/sphero/twin.mjs';\n" + lane + """
import {visit} from './pandora/lumen_dreamscape.mjs';
for await(const line of createInterface({input:process.stdin})){
  const result=visit(grow,roll,JSON.parse(line));
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify(result,(_,v)=>{
    if(typeof v==='number'&&!Number.isFinite(v))throw Error('nonfinite');
    return v;
  }));
}
"""
    return cmd


def play(board, prior, index, seed, sleep=True, *, level):
    data = dict(board=board, prior=prior, index=index, seed=seed, sleep=sleep, level=level)
    return json.loads(subprocess.check_output(command(), cwd=ROOT, timeout=300,
                      input=json.dumps(data, allow_nan=False).encode()))


def visit(folder, resume=None, level=False):
    board = lumen.grow(load(ROOT/"frankenbolt-lumen/genome.json"))
    state = load(resume) if resume else dict(seed=171217, index=0, prior=None, level=level)
    if state.get("level") != level or (resume and state.get("board") != board):
        raise ValueError("Checkpoint sensor model or board differs")
    if level and resume and not state["prior"]["memory"]["inquiry"]["base"]:
        raise ValueError("Missing calibrated place memory")
    if not level:
        print("Planar control only. No vertical channel, so place learning is unavailable.")
    folder.mkdir(parents=True, exist_ok=False)
    rows = []
    for i in range(6):
        prior, index, seed = state["prior"], state["index"], state["seed"]
        out = play(board, prior, index, seed, level=level)
        row = out["row"]
        rows.append(row)
        print(row["room"], row["tick"], row["cells"], row["stalled"], row["replayed"],
              "light samples", row["lightSamples"], "map rests", row["mapRests"], flush=True)
        state = dict(level=level, board=board, seed=seed, index=index+1, prior=out["state"])
        path = folder / f"sleep-{index+1}.json"
        path.write_text(json.dumps(state, allow_nan=False), encoding="utf8")
        state = load(path)
    awake = play(board, prior, index, seed, False, level=level)
    assert awake["row"]["commands"] == row["commands"]
    wake = play(board, state["prior"], index+1, seed, False, level=level)
    repeat = play(board, load(path)["prior"], index+1, seed, False, level=level)
    if wake != repeat:
        raise ValueError("Wake replay diverged")
    control = play(board, awake["state"], index+1, seed, False, level=level)
    changed = sum(a != b for a,b in zip(wake["row"]["commands"],control["row"]["commands"]))
    report = dict(source=SOURCE, seed=seed, rooms=rows, wake=wake["row"],
                  withoutLastRest=control["row"], changed=changed, restart=True)
    (folder/"report.json").write_text(json.dumps(report,indent=2)+"\n", encoding="utf8")
    print("Wake differences",changed,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--level", action="store_true")
    args = parser.parse_args()
    visit(args.folder, args.resume, args.level)
