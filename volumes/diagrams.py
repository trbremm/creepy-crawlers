"""Read shelf interaction diagrams into the existing field board compiler."""

import argparse
import json
from pathlib import Path

from .engine import name, require
from .field_board import compile_board
from .portable import FieldRunner
from .tensor_ir import original


def source(token, inputs):
    wire = name(token.removesuffix("~"))
    ref = "@" + wire if wire in inputs else wire + ".out"
    return {"from": ref, "delay": 1} if token.endswith("~") else ref


def parse(text):
    """Translate a drawing. The final part is the external boundary."""
    modules = {}
    family = entry = None
    for number, line in enumerate(text.splitlines(), 1):
        words = line.partition("#")[0].split()
        if not words:
            continue
        try:
            if family is None:
                family, = words
                require(family in ("relay", "fly"), "expected relay or fly")
                kind = "dip64" if family == "relay" else "arrow64"
                part = original(family)["part"]
            elif words[0] == "part":
                _, label, *ports = words
                entry = name(label)
                require(entry not in modules and entry not in ("R", "A"), "duplicate or reserved part")
                inputs = {name(p): kind for p in ports}
                require(len(inputs) == len(ports) > 0, "expected distinct input ports")
                nodes, outputs = {}, {}
                modules[entry] = dict(inputs=inputs, nodes=nodes, outputs=outputs)
            elif entry is None:
                raise ValueError("expected part declaration")
            elif len(words) == 3 and words[1] == "=>":
                port = name(words[2])
                require(port not in outputs, "duplicate output")
                outputs[port] = dict(type=kind, source=source(words[0], inputs))
            else:
                *legs, left, op, right, dest = words
                require(left == right == "->" and legs, "expected wires -> vertex -> wire")
                require(name(dest) not in inputs and dest not in nodes, "duplicate wire")
                args = [source(w, inputs) for w in legs]
                if op in ("R", "A"):
                    require(op == ("R" if family == "relay" else "A"), "wrong signal family")
                    nodes[dest] = dict(op=part["kernel"], inputs=args)
                else:
                    require(op in modules and op != entry, "expected an earlier part")
                    child = modules[op]
                    require(list(child["outputs"]) == ["out"], "child needs one output named out")
                    nodes[dest] = dict(use=op, inputs=dict(zip(child["inputs"], args, strict=True)))
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    require(entry and outputs, "missing external output")
    return dict(version=1, part=part, entry=entry, modules=modules)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawing", type=Path)
    parser.add_argument("--ticks", type=int, default=8)
    parser.add_argument("--pulse", type=int, default=0, help="tick, negative for quiet")
    parser.add_argument("--input", help="pulse this port (default first)")
    args = parser.parse_args()
    spec = parse(args.drawing.read_text(encoding="utf-8-sig"))
    runner = FieldRunner(compile_board(spec))
    ports = spec["modules"][spec["entry"]]["inputs"]
    port = args.input or next(iter(ports))
    if port not in ports or args.ticks < 1:
        parser.error("choose a declared input and a positive tick count")
    for t in range(args.ticks):
        values = {p: 0.0 if runner.dip else [0.0, 0.0] for p in ports}
        if t == args.pulse:
            values[port] = 0.625 if runner.dip else [0.625, 0.0]
        print(json.dumps(dict(tick=t, inputs=values, outputs=runner.step(values))))


if __name__ == "__main__":
    main()
