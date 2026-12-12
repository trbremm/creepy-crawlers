"""Compile a streaming field board and bundle its selected trained weights."""

import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from .engine import Compiler, keys, require
else:
    from engine import Compiler, keys, require


EXPORTS = Path(__file__).resolve().parents[1] / "docs" / "fly"


class FieldCompiler(Compiler):
    types_allowed = {"arrow64"}
    operations = {"fly_field_adder": (("arrow64", "arrow64"), "arrow64")}

    @staticmethod
    def literal(value, type_):
        require(type(value) is int and value == 0, "Field boards use the zero arrow for initial values")
        return 0


class RelayCompiler(FieldCompiler):
    types_allowed = {"dip64"}
    operations = {"shelf_relay": (("dip64",), "dip64")}


def relay_board(spec):
    part = spec["part"]
    keys(part, ("kernel","id","density"))
    require(part["id"]=="relay_avg_s3" and type(part["density"]) is int and part["density"]==1,
            "The shelf relay adapter supports relay_avg_s3 at density 1")
    root = Path(__file__).resolve().parent
    source = root.parent/"library"/"parts"/"relay_avg_s3.pt"
    meta = json.loads(source.with_suffix(".json").read_bytes())
    require(meta["ready"] is True and not meta.get("held") and meta["job"]=="relay"
            and meta["port"]["lag"]==1, "Expected ready one-tick relay metadata")
    exported = json.loads((root/"boards"/"relay.weights.json").read_bytes())
    require(all(exported[key]==value for key,value in part.items()) and
            exported["source_sha256"]==hashlib.sha256(source.read_bytes()).hexdigest(),
            "Relay export does not match the shelf checkpoint")
    graph = RelayCompiler(dict(version=spec["version"],entry=spec["entry"],
                               modules=spec["modules"],cases=[])).build(prune_dead=True)
    return dict(format="field-board-v1",program=graph,part=exported)


def strip_compiler(exported):
    """A compiler whose one trained operation, `strip`, has the exported part's port types."""
    ins, out = list(exported["inputs"]), exported["output"]

    class StripCompiler(FieldCompiler):
        types_allowed = {*ins, out}
        operations = {"strip": (tuple(ins), out)}
    return StripCompiler


def strip_board(spec):
    from .strip import load
    exported = load(spec["part"])
    graph = strip_compiler(exported)(dict(version=spec["version"], entry=spec["entry"],
                                          modules=spec["modules"], cases=[])).build(prune_dead=True)
    return dict(format="field-board-v1", program=graph, part=exported)


def load_export(filename, variable):
    text = (EXPORTS / filename).read_text(encoding="utf-8").strip()
    prefix = f"window.{variable}="
    require(text.startswith(prefix) and text.endswith(";"), f"Unexpected export wrapper in {filename}")
    return json.loads(text[len(prefix):-1])


def compile_board(spec):
    keys(spec, ("version", "part", "entry", "modules"))
    part = spec["part"]
    if part["kernel"]=="shelf_relay":
        return relay_board(spec)
    if part["kernel"]=="strip":
        return strip_board(spec)
    keys(part, ("kernel", "seed", "density"))
    require(part["kernel"] == "fly_field_adder", "Unknown field kernel")
    graph = FieldCompiler(dict(version=spec["version"], entry=spec["entry"],
                               modules=spec["modules"], cases=[])).build(prune_dead=True)
    fields = load_export("fly_field.js", "FLY_FIELD")["seeds"]
    field = fields[str(part["seed"])][str(part["density"])]
    weights = {k: v for k, v in field.items() if k != "check"}
    alpha = load_export("fly_parts.js", "FLY_PARTS")["consts"]["ALPHA"]
    return dict(format="field-board-v1", program=graph, part=dict(**part, alpha=alpha, weights=weights))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        board = compile_board(json.loads(args.descriptor.read_text(encoding="utf-8")))
        with args.output.open("x", encoding="utf-8") as file:
            json.dump(board, file, separators=(",", ":"), allow_nan=False)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
