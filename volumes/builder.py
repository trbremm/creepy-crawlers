"""Link lab parts into ordinary scalar modules before scheduling."""
from functools import lru_cache
import json
from pathlib import Path
import subprocess

from . import artifacts, diagrams, genome, relations, robot
from .engine import keys, name, require

HERE = Path(__file__).resolve().parent
RECIPES = {
    **{k: f"examples/{k}.json" for k in ("latch", "reflex", "reflex_history_buffer", "insulation")},
    **{k: f"boards/{k}.json" for k in ("fly", "relay", "mixed")},
    **{k: f"robots/{k}.json" for k in ("bolt_direct", "frankenbolt", "listening")},
    "hive_brake": "recipes/hive_brake.json",
    "coincidence": "recipes/coincidence.json",
}


@lru_cache(maxsize=1)
def readouts():
    result = subprocess.run(["node", str(HERE / "readouts.cjs")], capture_output=True, text=True)
    require(result.returncode == 0, result.stderr)
    return json.loads(result.stdout)


def hive(reader):
    """Two independent equality tests prevent an out-of-range column aliasing another row."""
    table = readouts().get(reader)
    require(table is not None, f"Unknown hive reader {reader}")
    ca = reader.startswith(("life_", "highlife_"))
    axes = {"center": 2, "neighbors": 9} if ca else {"state": 3, "symbol": 3}
    ports = ["alive"] if ca else ["write", "direction", "next_state"]
    require(len(table) == (18 if ca else 9) and all(len(row) == len(ports) for row in table),
            "Wrong hive table shape")
    nodes = {}
    for key, size in axes.items():
        for i in range(size):
            tag = f"{key}_{i}"
            nodes[tag] = genome.node("add", "@"+key, {"value": -i})
            nodes[tag+"_diff"] = genome.node("nonzero", tag+".out")
    first, second = axes
    outputs = {}
    for col, port in enumerate(ports):
        result = {"value": -1}
        for i in range(axes[first]):
            row = {"value": -1}
            for j in range(axes[second]):
                tag = f"{port}_{i}_{j}"
                value = table[i*axes[second]+j][col]
                nodes[tag] = genome.node("select", f"{second}_{j}_diff.out", row, {"value": value})
                row = tag+".out"
            tag = f"{port}_{i}"
            nodes[tag] = genome.node("select", f"{first}_{i}_diff.out", result, row)
            result = tag+".out"
        outputs[port] = dict(type="scalar", source=result)
    return dict(inputs=dict.fromkeys(axes, "scalar"), nodes=nodes, outputs=outputs)


def component(spec):
    keys(spec, ("source",), ("variant",))
    source = spec["source"]
    if source.startswith("flash "):
        _, board, _ = genome.variant(genome.gene(source), spec.get("variant", "auto"))
        return board
    keys(spec, ("source",))
    if source.startswith("hive/"):
        return dict(entry="reader", modules={"reader": hive(source[5:])})
    if source.startswith("relation/"):
        tree = source[9:]
        return relations.descriptor(json.loads(tree) if tree.startswith("[") else tree)
    require(source in RECIPES, f"Unknown import {source}")
    board = artifacts.read(HERE / RECIPES[source])
    if board.get("body") in robot.BODIES:
        robot.compile_robot(board)
        return robot.scalar_board(board, robot.BODIES[board["body"]])
    require("modules" in board and not {"part","parts","imports"}.intersection(board),
            f"{source} needs a separate runtime or adapter")
    artifacts.build(board)
    return board


def link(recipe):
    modules = dict(recipe["modules"])
    for alias, spec in recipe["imports"].items():
        board = component(spec)
        names = {k: name(alias) if k == board["entry"] else name(alias+"__"+k)
                 for k in board["modules"]}
        for key, module in board["modules"].items():
            dest = names[key]
            require(dest not in modules, f"Duplicate module {dest}")
            nodes = {k: dict(n, use=names[n["use"]]) if "use" in n else n
                     for k, n in module["nodes"].items()}
            modules[dest] = dict(module, nodes=nodes)
    return {**{k:v for k,v in recipe.items() if k != "imports"}, "modules":modules}


def make(source, reference=None):
    path = HERE / RECIPES[source] if source in RECIPES else Path(source)
    spec = (diagrams.parse(path.read_text(encoding="utf-8-sig"))
            if path.suffix == ".diagram" else artifacts.read(path))
    if "body" in spec:
        require(reference is None, "Robot genomes carry their own checks")
        return robot.compile_robot(spec)
    if "imports" not in spec:
        return artifacts.build(spec, reference)
    require(not {"part", "parts"}.intersection(spec), "Imports require a scalar board")
    result = artifacts.build(link(spec), reference)
    payload = result["payload"]
    payload["builder"] = dict(recipe_sha256=artifacts.digest(spec), imports=spec["imports"])
    result["sha256"] = artifacts.digest(payload)
    artifacts.verify(result)
    return result
