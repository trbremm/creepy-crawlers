"""Recover an archive from Yin's first complete adaptive trace, off the live path."""
import json
import subprocess
import sys
from pathlib import Path

from .spark_episodic import ROOT, command, digest, gene, load

REBUILD = """
import {recall} from './volumes/spark_episodic.mjs';
import assert from 'node:assert/strict';
for await(const line of createInterface({input:process.stdin})){
  const {board,state,samples}=JSON.parse(line);
  const brain=recall(board);
  for(const sample of samples)brain.sense(sample);
  const {archive,...sheet}=brain.save();
  assert.deepEqual(sheet,state.adaptive.sheet);
  const fork=grow(board,{...state,archive});
  const restored=fork.save();
  const ids=fork.dream('lifetime');
  if(attempts)throw Error('Network attempt');
  console.log(JSON.stringify({restored,ids}));
}
"""


def rebuild(folder):
    source = folder / "checkpoint.json"
    original = source.read_bytes()
    doc = load(source)
    parent = doc.pop("checksum")
    card = gene.write()
    if digest(doc) != parent or doc["core"] != "spark_adaptive" or doc["genome"] != card["parent"]:
        raise ValueError("Invalid adaptive parent")
    with (folder / "window-01.jsonl").open(encoding="utf-8") as src:
        samples = [r["sample"] for r in map(json.loads, src) if r["event"] == "frame"]
    cmd = command()
    cmd[-1] = cmd[-1].split("import {school,life,resume}")[0] + REBUILD
    raw = json.dumps(dict(board=gene.grow(card), state=doc["state"], samples=samples), allow_nan=False)
    result = json.loads(subprocess.check_output(cmd, cwd=ROOT, input=raw.encode()))
    state = result["restored"]
    if {k:v for k,v in state.items() if k != "archive"} != doc["state"]:
        raise ValueError("Parent state changed")
    child = dict(doc, core="spark_episodic", genome=card, parent=parent, state=state)
    out = folder / "episodic-fork.json"
    payload = dict(child, checksum=digest(child))
    if not out.exists():
        with out.open("x", encoding="utf-8") as dst:
            json.dump(payload, dst, allow_nan=False)
    if load(out) != payload or source.read_bytes() != original:
        raise ValueError("Unexpected checkpoint change")
    a = state["archive"]
    ticks = {e["tick"] for b in a["bins"] for e in (b["peak"], b["sample"])}
    ticks.update(e["tick"] for e in a["rare"] if e)
    print("Distinct archived ticks", len(ticks), "range", min(ticks), max(ticks))
    print("Disposable dream probe", result["ids"])


if __name__ == "__main__":
    rebuild(Path(sys.argv[1]))
