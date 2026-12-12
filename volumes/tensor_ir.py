"""Exact wiring tensors for the two frozen volume tasks. Torch is optional."""
import json
from pathlib import Path

from . import artifacts
from .engine import keys, require
from .field_board import compile_board

BOARDS = Path(__file__).with_name("boards")
PAD, RELAY, ADD, CALL, OUT = range(5)
ZERO = [0] * 6
MAX_ROWS = 40


def loads(text):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate JSON key")
        return dict(pairs)
    return json.loads(text, object_pairs_hook=unique)


def original(task):
    require(task in ("relay", "fly"), "Unknown task")
    return artifacts.read(BOARDS / (task + ".json"))


def contract(task, spec):
    root = spec["modules"][spec["entry"]]
    return dict(task=task, version=spec["version"], entry=spec["entry"], part=spec["part"],
                inputs=list(root["inputs"].items()),
                outputs=[(k, v["type"]) for k, v in root["outputs"].items()])


def encode(task, spec):
    """Number local nodes by first use, starting at ordered outputs."""
    expected = original(task)
    require(contract(task, spec) == contract(task, expected)
            and type(spec["version"]) is int
            and all(type(spec["part"][k]) is type(v) for k, v in expected["part"].items()),
            "Changed board contract")
    modules = spec["modules"]
    require(1 <= len(modules) <= 8, "Module budget exceeded")
    seen, planes = set(), []
    kind = "dip64" if task == "relay" else "arrow64"

    def visit(label):
        require(label not in seen, "Each child must have one instance")
        seen.add(label)
        index = len(planes)
        rows = []
        planes.append(rows)
        mod = modules[label]
        keys(mod, ("inputs", "nodes", "outputs"))
        if index:
            require(mod["inputs"] == {"x": kind} and list(mod["outputs"]) == ["out"],
                    "Expected unary child x -> out")
        nodes = mod["nodes"]
        require(len(nodes) + len(mod["outputs"]) <= MAX_ROWS, "Row budget exceeded")
        ports = list(mod["inputs"])
        ids = {}

        def wire(ref):
            delay = 0
            if isinstance(ref, dict):
                keys(ref, ("from",), ("delay", "initial"))
                delay = ref.get("delay", 0)
                require(type(delay) is int and delay in (0, 1) and ref.get("initial", 0) == 0,
                        "Expected wire or one zero-initialized register")
                ref = ref["from"]
            if ref.startswith("@"):
                return [ports.index(ref[1:]), delay]
            name, socket = ref.split(".")
            require(socket == "out" and name in nodes, "Unknown source")
            if name not in ids:
                slot = len(ports) + len(ids)
                ids[name] = slot
                row = []
                rows.append(row)
                node = nodes[name]
                if "use" in node:
                    keys(node, ("use", "inputs"))
                    op, target = CALL, visit(node["use"])
                    args = [node["inputs"]["x"]]
                else:
                    op, target = (RELAY if task == "relay" else ADD), 0
                    args = node["inputs"]
                row.extend([op, target, *wire(args[0]), *(wire(args[1]) if op == ADD else [-1, 0])])
            return [ids[name], delay]

        outputs = [[OUT, i, *wire(v["source"]), -1, 0]
                   for i, v in enumerate(mod["outputs"].values())]
        require(len(ids) == len(nodes), "Unreachable node")
        rows.extend(outputs)
        return index

    visit(spec["entry"])
    require(len(seen) == len(modules), "Unused module")
    compile_board(spec)
    width = max(map(len, planes))
    return [rows + [ZERO.copy() for _ in range(width - len(rows))] for rows in planes]


def decode(task, planes):
    """Decode candidate rows under a caller-selected ABI. Replay separately."""
    spec = original(task)
    root = spec["modules"][spec["entry"]]
    kind = next(iter(root["inputs"].values()))
    require(type(planes) is list and 1 <= len(planes) <= 8, "Expected module stack")
    for i, rows in enumerate(planes):
        require(type(rows) is list and 1 <= len(rows) <= MAX_ROWS, "Invalid module size")
        mod = root if not i else dict(inputs={"x": kind}, outputs={"out": {"type": kind}})
        spec["modules"][f"m{i}" if i else spec["entry"]] = mod
        mod["nodes"] = nodes = {}
        ports = list(mod["inputs"])
        outputs = list(mod["outputs"])

        def wire(slot, delay):
            require(0 <= slot < len(ports) + len(rows) and delay in (0, 1), "Invalid wire")
            ref = "@" + ports[slot] if slot < len(ports) else f"n{slot-len(ports)}.out"
            return {"from": ref, "delay": 1} if delay else ref

        written = []
        for row in rows:
            require(type(row) is list and len(row) == 6 and all(type(x) is int for x in row),
                    "Expected six integers")
            op, target, a, da, b, db = row
            if op == PAD:
                continue
            src = wire(a, da)
            if op == OUT:
                require(0 <= target < len(outputs), "Invalid output")
                mod["outputs"][outputs[target]]["source"] = src
                written.append(target)
            elif op == CALL:
                require(0 < target < len(planes), "Invalid child")
                nodes[f"n{len(nodes)}"] = dict(use=f"m{target}", inputs={"x": src})
            else:
                require(op == (RELAY if task == "relay" else ADD), "Wrong kernel")
                args = [src, wire(b, db)] if op == ADD else [src]
                nodes[f"n{len(nodes)}"] = dict(op=spec["part"]["kernel"], inputs=args)
        require(written == list(range(len(outputs))), "Missing or unordered outputs")
    require(encode(task, spec) == planes, "Noncanonical wiring tensor")
    return spec


if __name__ == "__main__":
    for task in ("relay", "fly"):
        source = original(task)
        target = encode(task, source)
        artifacts.build(decode(task, target))
        print(artifacts.encode(dict(format="volume-wiring-v1", family=task, split="demo",
                                    context=contract(task, source), target=target)))
