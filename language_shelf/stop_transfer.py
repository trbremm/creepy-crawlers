"""Compare the external shelf grammar learner at 1ccb076a on the same question."""
import json
from itertools import product
from pathlib import Path
import subprocess
import sys

from volumes.calculus import Vertex, graph, witness
from .stop_repair import EVENTS, teacher
from .stop_wire import BIT

# Keep the entire reference graph in the harness. Only the callback returns observations.
DRIVER = """
const {inferMemory} = require(process.argv[1])
const {rows,extra} = JSON.parse(require("fs").readFileSync(0, "utf8"))
function replay(word) {
  let s = 0, y
  for (const x of word) [y,s] = rows[s][x]
  return y
}
console.log(JSON.stringify(inferMemory(rows[0].length,replay,Infinity,extra)))
"""


def compare(path):
    target = teacher()
    edges = graph(target)
    ids = {s: i for i, s in enumerate(edges)}
    rows = [[[y, ids[t]] for y, t in moves.values()] for moves in edges.values()]

    def trial(extra):
        data = json.dumps(dict(rows=rows, extra=extra))
        fit = json.loads(subprocess.check_output(
            ["node", "-e", DRIVER, str(Path(path).resolve())], input=data, text=True))

        def step(s, x):
            y, t = fit["table"][s*len(EVENTS) + target.inputs.index(x)]
            return t, y

        v = Vertex(target.inputs, BIT, 0, step, "grammar")
        diff = witness(target, v)
        probes = ["".join(target.inputs[i] for i in split["probe"]) for split in fit["splits"]]
        return dict(probes=probes, states=fit["states"], queries=fit["queries"], ticks=fit["ticks"],
                    diff="".join(diff) if diff else None)

    runs, extra = [], []
    for _ in range(4):
        result = trial(extra)
        runs.append(result)
        if not result["diff"]:
            break
        extra = [target.inputs.index(x) for x in result["diff"]]
    screen = {}
    for word in ["G", "FSGH", *("".join(w) for n in (2, 3) for w in product(EVENTS, repeat=n))]:
        screen[word] = trial([target.inputs.index(x) for x in word])
    return dict(precomputed_edges=len(rows)*len(EVENTS), runs=runs,
                successes=[w for w, row in screen.items() if not row["diff"]],
                controls={w: screen[w] for w in ("G", "GH", "GHA", "FS", "FSGH")})


if __name__ == "__main__":
    print(json.dumps(compare(sys.argv[1]), indent=2))
