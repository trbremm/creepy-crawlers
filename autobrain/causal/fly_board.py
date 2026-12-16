"""Lower the fly's grown chain to a compiler board and compare it with the hand board.

    python autobrain/causal/fly_board.py      # -> results/fly_grown_board.json, results/fly_board.json

Card (autobrain/bodies/fly.body.json) + blind overlay (overlays/fly.overlay.json) -> rules.grow -> want lines
-> a strip board in the format of the hand board volumes/boards/strip_fly.json (one arrow adder per `add` line,
a rung's want reaching the next rung one tick late). Gains live on the host in both boards; a link of the chain
that has no number in fly_found.json is not wired and is reported.

Round trip: (1) the grown board and the hand board are the same graph once the hand's names are translated
(HAND_INPUTS says what each hand input is in the card's words); (2) both are built by `python -m volumes build`
and fed the same 200 ticks of random inputs through `python -m volumes run`; outputs must be equal.
"""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules   # noqa: E402

# what each input of the hand board is, in the grown chain's words (volumes/boards/strip_fly.json, fly/fly.py Brain)
HAND_INPUTS = {"eye": "e_eyeH_to_flow", "flow": "flow", "tilt": "tilt", "halt": "halt", "height": "e_eyeV_to_vz", "vz": "vz",
               "heading": "e_eyeH_to_r", "yawRate": "r"}


def load():
    card = json.loads((ROOT/"autobrain/bodies/fly.body.json").read_text(encoding="utf-8"))
    overlay = json.loads((HERE/"overlays/fly.overlay.json").read_text(encoding="utf-8"))
    found = json.loads((HERE/"fly_found.json").read_text(encoding="utf-8"))
    return card, overlay, found


def lower(lines, found, part):
    """`add` lines -> strip board. Returns the board and the links left unwired (no number)."""
    rung_of = {l["acts"][0]: l["want"].rsplit("/", 1)[1] for l in lines if l["does"] == "add"}
    nodes, inputs, unwired = {}, {}, []
    for l in lines:
        if l["does"] != "add":
            continue
        own = l["senses"][-1]
        node = l["want"].rsplit("/", 1)[1]
        ins = []
        for w in l["senses"][:-1]:
            if f"{own}<-{w}" not in found["wants"]:
                unwired.append(f"{own}<-{w}")
                continue
            if w in rung_of:
                ins.append({"from": rung_of[w] + ".out", "delay": 1})
            else:                                   # a located arrow: the host hands it over, scaled, per reader
                inputs[f"{w}_to_{own}"] = "arrow64"
                ins.append(f"@{w}_to_{own}")
        if len(ins) != 1:
            raise SystemExit(f"{node}: {len(ins)} wired wants; this lowering wires one want and one own sense per adder")
        inputs[own] = "arrow64"
        nodes[node] = {"op": "strip", "inputs": ins + [f"@{own}"]}
    board = {"version": 1, "part": part, "entry": "flight",
             "modules": {"flight": {"inputs": inputs, "nodes": nodes,
                                    "outputs": {n: {"type": "arrow64", "source": n + ".out"} for n in nodes}}}}
    return board, unwired


def shape(board, rename_in=None):
    """A board as a name-free graph: every node as (what it reads), nodes named by their own-sense input."""
    m = board["modules"][board["entry"]]
    rin = rename_in or {k: k for k in m["inputs"]}
    own = {n: rin[v["inputs"][1][1:]] for n, v in m["nodes"].items()}
    out = {}
    for n, v in m["nodes"].items():
        a = v["inputs"][0]
        first = ("in", rin[a[1:]]) if isinstance(a, str) else ("node", own[a["from"].split(".")[0]], a.get("delay", 0))
        out[own[n]] = first
    return out, {own[n]: n for n in m["nodes"]}


def run(artifact, stream):
    text = "\n".join(json.dumps(x) for x in stream) + "\n"
    out = subprocess.run([sys.executable, "-S", "-m", "volumes", "run", str(artifact)], input=text, capture_output=True,
                         text=True, cwd=ROOT, check=True)
    return [json.loads(x) for x in out.stdout.splitlines()]


def main():
    card, overlay, found = load()
    lines, _ = rules.grow(card, overlay)
    hand = json.loads((ROOT/"volumes/boards/strip_fly.json").read_text(encoding="utf-8"))
    board, unwired = lower(lines, found, hand["part"])
    (HERE/"results"/"fly_grown_board.json").write_text(json.dumps(board, indent=1) + "\n", encoding="utf-8")
    g_shape, g_names = shape(board)
    h_shape, h_names = shape(hand, HAND_INPUTS)
    same = g_shape == h_shape
    with tempfile.TemporaryDirectory() as tmp:
        arts = {}
        for name, b in (("grown", board), ("hand", hand)):
            src = Path(tmp)/f"{name}.board.json"
            src.write_text(json.dumps(b), encoding="utf-8")
            out = subprocess.run([sys.executable, "-S", "-m", "volumes", "build", str(src), "--out", str(Path(tmp)/f"{name}.json")],
                                 capture_output=True, text=True, cwd=ROOT)
            if out.returncode:
                raise SystemExit(out.stdout + out.stderr)
            v = subprocess.run([sys.executable, "-S", "-m", "volumes", "verify", str(Path(tmp)/f"{name}.json")],
                               capture_output=True, text=True, cwd=ROOT)
            arts[name] = dict(path=Path(tmp)/f"{name}.json", verify=v.returncode == 0)
        rng = random.Random(7)
        back = {v: k for k, v in HAND_INPUTS.items()}
        stream_g = [{k: [rng.uniform(-.6, .6), rng.uniform(-.6, .6)] for k in board["modules"]["flight"]["inputs"]}
                    for _ in range(200)]
        stream_h = [{back[k]: v for k, v in row.items()} for row in stream_g]
        og, oh = run(arts["grown"]["path"], stream_g), run(arts["hand"]["path"], stream_h)
        worst = max(abs(a - b) for rg, rh in zip(og, oh) for own, gn in g_names.items()
                    for a, b in zip(rg[gn], rh[h_names[own]]))
    res = dict(format="fly-board-round-trip", written_by="claude:kvy6fl", grown_nodes=len(g_shape), hand_nodes=len(h_shape),
               same_graph=same, grown_shape={k: list(v) for k, v in g_shape.items()},
               hand_shape={k: list(v) for k, v in h_shape.items()},
               names={own: [g_names[own], h_names.get(own)] for own in g_names},
               unwired_links=unwired, built=dict(grown=arts["grown"]["verify"], hand=arts["hand"]["verify"]),
               replay_ticks=200, worst_output_difference=worst)
    (HERE/"results"/"fly_board.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("same_graph", "grown_nodes", "unwired_links", "built", "worst_output_difference", "names")}))
    return 0 if same and worst == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
