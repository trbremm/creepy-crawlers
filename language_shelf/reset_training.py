"""Give the grammar learner separate examples without adding a deployment event."""
import json
from pathlib import Path
import subprocess
import sys

from volumes.calculus import Vertex, graph, witness
from volumes.history import load_table
from .reset_lessons import SYMBOLS, step
from .stop_repair import teacher

DRIVER = """
const {inferMemory} = require(process.argv[1])
const {rows,extra} = JSON.parse(require("fs").readFileSync(0, "utf8"))
const reset = rows[0].length, cache = new Map()
let work = 0
function replay(word) {
  const suffix = word.slice(word.lastIndexOf(reset)+1)
  if (!suffix.length) return 0
  const key = suffix.join(",")
  if (cache.has(key)) return cache.get(key)
  let s = 0, y
  for (const x of suffix) [y,s] = rows[s][x]
  work += suffix.length
  cache.set(key,y)
  return y
}
const fit = inferMemory(reset+1,replay,Infinity,extra)
console.log(JSON.stringify({...fit,work,calls:cache.size,keys:[...cache.keys()]}))
"""


def train(path, v, policy):
    symbols = v.inputs + ("|",)
    edges = graph(v)
    ids = {s: i for i, s in enumerate(edges)}
    rows = [[[y, ids[t]] for y, t in moves.values()] for moves in edges.values()]
    runs, seeds, seen = [], [], set()
    for _ in range(4):
        word = "|".join(seeds)
        data = json.dumps(dict(rows=rows, extra=[symbols.index(x) for x in word]))
        fit = json.loads(subprocess.check_output(
            ["node", "-e", DRIVER, str(Path(path).resolve())], input=data, text=True))

        # Erase the training operation before the independent product check.
        seen.update(fit["keys"])
        table = dict(inputs=v.inputs, outputs=v.outputs, moves=[])
        for i in range(fit["states"]):
            start = i * len(symbols)
            table["moves"].append([[t, y] for y, t in fit["table"][start:start+len(v.inputs)]])
        child = load_table(table)
        diff = witness(v, child)
        runs.append(dict(seed=word, states=len(graph(child)), calls=fit["calls"],
                         ticks=fit["work"], queries=fit["queries"], diff="".join(diff or ())))
        if not diff:
            break
        if policy == "latest":
            seeds.clear()
        seeds.append("".join(diff[:-1] if policy == "trim" else diff))
    return dict(runs=runs, unique=len(seen), source_edges=len(rows)*len(v.inputs),
                table=table if policy == "trim" else None)


def experiment(path):
    fork = Vertex(tuple(x for x in SYMBOLS if x != "|"), (0, 1), "", step, "fork")
    return {v.label: {p: train(path, v, p) for p in ("latest", "join", "trim")}
            for v in (fork, teacher())}


if __name__ == "__main__":
    print(json.dumps(experiment(sys.argv[1]), indent=2))
