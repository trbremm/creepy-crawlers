"""Replay the three frozen #134 writers and export their vote as Python."""
import json
import math
from pathlib import Path
import subprocess

import torch
import glue

HERE = Path(__file__).resolve().parent
OUT = HERE / "python142"
CUES = [(i % 3 - 1, i // 3 - 1) for i in range(9)]


def vote(requests):
    cache = torch.load(glue.ROOT / "cache.pt", weights_only=True)
    ids = torch.tensor([[3 + cache["texts"].index(t) for t in pair] + [2]
                        for pair in requests])
    votes = []
    for seed in glue.SEEDS:
        net = glue.model(cache["bank"])
        net.load_state_dict(torch.load(glue.ROOT / f"glue{seed}.pt", weights_only=True))
        votes.append(glue.generate(net.eval(), ids))
    return torch.stack(votes, dim=1)


def node(js, data):
    return json.loads(subprocess.check_output(
        ["node", "-e", js], cwd=HERE, input=json.dumps(data), text=True))


DEVELOP = """
const {develop, fields, T, threshold} = require('../../volumes/genome_colonies.cjs');
const parts = JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify({fields,T,threshold,parts:parts.map(b=>({
  nodes:develop(b.net).nodes, heads:b.heads, gain:b.gain, hunt:b.hunt
}))}));
"""

REFERENCE = """
const {moves} = require('../../volumes/sex_predator.cjs');
const {founder} = require('../../volumes/sex_predator.cjs');
const [actual,[a,b,s,c,d,f]] = JSON.parse(require('fs').readFileSync(0,'utf8'));
const target = [11,29].map((id,i)=>{
  const part = structuredClone(founder(id)[0]);
  part.hunt = Boolean(i);
  for(const h of part.heads) h.angle += [a,b][i]*Math.PI;
  return part;
});
const n = target[0].net;
n.bud.stride = s?1.488:1.332;
n.copy.distance = c?2.18:1.82;
n.dock.reach = d?2.48:2.12;
n.fire.gain = f?5.32:3.88;
console.log(JSON.stringify([moves(actual), moves(target)]));
"""


def emit(board):
    """Specialize the delayed sums to the developed graph. No prompt or targets."""
    lines = ['"""Generated crawler. Run with food x y and hunter x y, each -1, 0 or 1."""',
             "from math import hypot, tanh", ""]
    for part in board["parts"]:
        name = "hunter" if part["hunt"] else "food"
        cells = part["nodes"]
        lines += ["", f"def {name}(x, y):", f"    zero = [0.0] * {len(cells)}",
                  "    initial = ["]
        for cell in cells:
            a, b = [max(0., 1 - math.dist(cell["p"], p) / 1.65) for p in board["fields"]]
            lines.append(f"        tanh({cell['sense']} * (x * {a} + y * {b})),")
        delay = max(e["delay"] for c in cells for e in c["inputs"])
        lines += ["    ]", f"    history = [zero] * {delay} + [initial]",
                  "    output = [initial[0]]", f"    for _ in range({board['T'] - 1}):",
                  "        values = ["]
        for cell in cells:
            terms = [f"history[-{e['delay']}][{e['from']}] * {e['weight']}"
                     for e in cell["inputs"]]
            total = " + ".join(terms) or "0."
            lines.append(f"            tanh({cell['hold']} * history[-1][{cell['id']}]"
                         f" + {cell['gain']} * ({total})),")
        lines += ["        ]", "        history.append(values)", "        output.append(values[0])",
                  "    dx = dy = 0.0"]
        for h in part["heads"]:
            lines += [f"    z = output[{h['tick']}]", f"    v = {part['gain']} * ((z > {board['threshold']}) - (z < -{board['threshold']}))",
                      f"    dx += v * {math.cos(h['angle'])}", f"    dy += v * {math.sin(h['angle'])}"]
        lines.append("    return dx, dy")
    return "\n".join(lines) + """


def move(fx, fy, hx, hy):
    x, y = food(fx, fy)
    u, v = hunter(hx, hy)
    r = hypot(x + u, y + v)
    return (0., 0.) if r < 1e-9 else (.42 * (x + u) / r, .42 * (y + v) / r)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    for axis in ("food_x", "food_y", "hunter_x", "hunter_y"):
        parser.add_argument(axis, type=int, choices=(-1, 0, 1))
    args = parser.parse_args()
    print("Step (%+.4f, %+.4f)" % move(args.food_x, args.food_y, args.hunter_x, args.hunter_y))
"""


def run(source):
    namespace = {"__name__": "crawler"}
    exec(compile(source, "crawler.py", "exec"), namespace)
    return [namespace["move"](*f, *h) for f in CUES for h in CUES]


def differences(a, b):
    return [i for i in range(81) if math.dist(a[i], b[i]) > 1e-8]


def main():
    torch.set_num_threads(1)
    rows = [r for r in glue.dataset() if r["order"] == 0 and
            r["text"] == [glue.BEHAVIOR[r["policy"]][0], glue.BODY[r["growth"]][0]]]
    votes = vote([r["text"] for r in rows])
    OUT.mkdir(exist_ok=True)
    report, results = [], {}
    for row, writers in zip(rows, votes):
        key = row["policy"], row["growth"]
        bits = writers.median(dim=0).values.tolist()
        genome = glue.compile_genome(glue.code(bits))
        board = node(DEVELOP, genome)
        source = emit(board)
        moves = run(source)
        actual, target = node(REFERENCE, [genome, row["bits"]])
        assert not differences(moves, actual)
        results[key] = (bits, moves, board)
        report.append(dict(**row, votes=writers.tolist(), majority=bits,
                           links=sum(len(c["inputs"]) for c in board["parts"][0]["nodes"]),
                           matched=81-len(differences(moves, target))))
        if key in {(2,3), (0,3), (2,1)}:
            name = {(2,3): "both", (0,3): "cautious", (2,1): "strong"}[key]
            (OUT / (name + ".py")).write_text(source)
            print(name, bits, report[-1]["links"])
    print("exact", sum(r["matched"] == 81 for r in report), len(report))
    (OUT / "votes.json").write_text(json.dumps(report, indent=1))
    bits, base, board = results[2,3]
    for key, index in [((0,3),1), ((2,1),5)]:
        other, target, _ = results[key]
        swapped = bits.copy()
        swapped[index] = other[index]
        assert swapped == other
        updated = run(emit(node(DEVELOP, glue.compile_genome(glue.code(swapped)))))
        assert not differences(updated, target)
        changed = differences(base, updated)
        print(index, len(changed), changed[0], base[changed[0]], updated[changed[0]])
    perturb(board, base)


def perturb(board, base):
    edges = board["parts"][0]["nodes"][0]["inputs"]
    for edge in edges:
        old = edge["weight"]
        edge["weight"] = 100
        updated = run(emit(board))
        changed = differences(base, updated)
        if changed:
            reference = node("""
const {signal, quantize} = require('../../volumes/genome_colonies.cjs');
const {parts, fields} = JSON.parse(require('fs').readFileSync(0,'utf8'));
const vectors = parts.map(({nodes, heads, gain})=>Array.from({length:9}, (_,i)=>{
  const cue = [i%3-1, Math.floor(i/3)-1];
  // Ownership only affects lesion experiments. All links are live here.
  const z = signal({nodes, owners:[]},cue,{points:fields,amp:[1,1]}).map(quantize);
  return [Math.cos, Math.sin].map(fn=>heads.reduce((v,h)=>v+gain*z[h.tick]*fn(h.angle),0));
}));
console.log(JSON.stringify(vectors[0].flatMap(([x,y])=>vectors[1].map(([u,v])=>{
  const r = Math.hypot(x+u,y+v);
  return r<1e-9?[0,0]:[.42*(x+u)/r,.42*(y+v)/r];
}))));
""", board)
            assert not differences(updated, reference)
            print(edge, old, len(changed), changed[0])
            return
        edge["weight"] = old
    print("no witness")


if __name__ == "__main__":
    main()
