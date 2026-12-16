"""Dream on a private fork and score next-sensor forecasts without new learning."""
import json
import subprocess
import sys
from pathlib import Path

from .spark_adaptive import digest, gene, load, ROOT
from .spark_rest import batch

PROBE = """
import {recall} from './volumes/spark_adaptive.mjs';
import fs from 'node:fs';
const {board, sheets, runs} = JSON.parse(fs.readFileSync(0,'utf8'));
const names = board.delay.ports.flatMap(([name,units]) => units.flatMap(()=>[name,name]));
function score(sheet, samples) {
  const memory = recall(board,{...sheet,prev:null,trail:[],last:null});
  let previous, n=0, sum=0;
  for (const sample of samples) {
    const {forecast,target}=memory.sense(sample,{freeze:true});
    if(previous) target.forEach((v,i)=>{
      if(v<0 || names[i]==='applied_roll') return;
      n++; sum+=(previous[i]-v)**2;
    });
    previous=forecast;
  }
  if(!n) throw Error('No comparable observations');
  return {n,mse:sum/n};
}
console.log(JSON.stringify(runs.map(samples=>sheets.map(sheet=>score(sheet,samples)))));
"""


def dream(folder, other):
    source = folder / "checkpoint.json"
    doc = load(source)
    parent = doc.pop("checksum")
    if digest(doc) != parent or doc["core"] != "spark_adaptive":
        raise ValueError("Invalid source")
    board = gene.grow(doc["genome"])
    modes = ["none", "uniform", "priority"]
    rests = batch(board, [dict(saved=doc["state"], rest=m) for m in modes])
    sheets = [r["state"]["adaptive"]["sheet"] for r in rests]
    assert rests[0]["state"] == doc["state"]
    assert len(rests[1]["replayed"]) == len(rests[2]["replayed"]) > 0
    assert sheets[2]["rests"] == sheets[0]["rests"] + 1
    assert all(s["ticks"] == sheets[0]["ticks"] for s in sheets)
    child = dict(doc, parent=parent, state=rests[2]["state"])
    out = folder / "dream-priority.json"
    result = dict(child, checksum=digest(child))
    if not out.exists():
        with out.open("x", encoding="utf-8") as f:
            json.dump(result, f, allow_nan=False)
    assert load(out) == result
    restored = batch(board, [dict(saved=load(out)["state"], rest="none")])[0]
    assert restored["state"] == child["state"]

    def samples(path):
        with path.open(encoding="utf-8") as src:
            return [x["sample"] for x in map(json.loads, src) if x["event"] == "frame"]

    run = samples(folder / "window-01.jsonl")
    assert len(run) == sheets[0]["ticks"]
    ticks = rests[2]["replayed"]
    print("Selected host-independent sensor ticks", ticks)
    print("Seconds before end", [round(run[-1]["t"]-run[t-1]["t"], 2) for t in ticks])
    runs = [run, run[-65:], *map(samples, other)]
    payload = json.dumps(dict(board=board, sheets=sheets, runs=runs), allow_nan=False)
    scores = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", PROBE], cwd=ROOT, input=payload.encode()))
    for seq, row in zip(runs, scores, strict=True):
        print(len(seq), row[0]["n"], dict(zip(modes, [x["mse"] for x in row])))
    assert load(source)["checksum"] == parent


if __name__ == "__main__":
    dream(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
