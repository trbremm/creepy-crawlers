"""Typed mixed schedules: several trained parts on one board, one weight set per part.

`parts` maps an operation name to a part. A strip part (`{"kernel": "strip", "id", "density"}`)
may take any name and gets the port types of its export; the two older kernels are keyed by
their own names (`shelf_relay`, `fly_field_adder`). Nodes use the part's name as their `op`.
Every part must contribute to a live output. Each node is its own instance with its own state."""
import math
from fractions import Fraction

from .engine import keys, name, require, scalar
from .field_board import FieldCompiler, RelayCompiler, compile_board
from .portable import FieldRunner, kernel_ports, vector

DIP = "shelf_relay"
ADD = "fly_field_adder"
WIDTH = {"dip64": 1, "arrow64": 2}
GAIN = "gain"   # a constant: only literal values ({"value": "-37/100"}), exact rationals, never a wire
# Geometric operations with no weights (shelf type "geometry"). Each is exact arithmetic on arrows.
ADAPTERS = {
    "dip_x": (("dip64",), "arrow64"),             # (d, 0)
    "dip_y": (("dip64",), "arrow64"),             # (0, d)
    "x_of": (("arrow64",), "dip64"),              # v.x
    "y_of": (("arrow64",), "dip64"),              # v.y
    "mirror_y": (("arrow64",), "arrow64"),        # (v.x, -v.y)
    "scale": (("arrow64", GAIN), "arrow64"),      # k v; a half-turn is k = -1
    "scale_dip": (("dip64", GAIN), "dip64"),      # k d
    "clip_dip": (("dip64", GAIN), "dip64"),       # d clamped to [-k, k]
    "rotate": (("arrow64", "arrow64"), "arrow64"),  # v turned by the angle atan2(u.y, u.x) of u
    "pack": (("dip64", "dip64"), "arrow64"),      # (a, b): two laws into one arrow
    "shift": (("arrow64", GAIN), "arrow64"),      # v + (k, k)
    "shift_dip": (("dip64", GAIN), "dip64"),      # d + k
    "clip": (("arrow64", GAIN), "arrow64"),       # each component clamped to [-k, k]
    "scale_xy": (("arrow64", GAIN, GAIN), "arrow64"),  # (kx v.x, ky v.y)
    "plus": (("arrow64", "arrow64"), "arrow64"),  # v + u, exact (a learned adder is fsum_*)
    "switch": (("dip64", "arrow64", "arrow64"), "arrow64"),  # u if flag >= 1/2 else v: a time switch from the body
    "times": (("dip64", "dip64"), "dip64"),       # a b, exact: a carrier demodulator's product (hand rule; declare it)
    "over": (("dip64", "dip64", GAIN), "dip64"),  # a / max(b, k), k > 0: a normaliser (hand rule; declare it)
    "max": (("dip64", "dip64"), "dip64"),         # the larger of a and b, exact: a ring's peak read pairwise (hand rule)
    "threshold": (("dip64", GAIN, GAIN, GAIN), "dip64"),  # hi if d > t else lo, (d, t, hi, lo): a level want (hand rule)
}


def geometry(op, args):
    """The adapters' arithmetic; args are (x, y) pairs for ports and floats for gains."""
    if op == "dip_x":
        return (args[0][0], 0.)
    if op == "dip_y":
        return (0., args[0][0])
    if op == "x_of":
        return (args[0][0], 0.)
    if op == "y_of":
        return (args[0][1], 0.)
    if op == "mirror_y":
        return (args[0][0], -args[0][1])
    k = args[1] if len(args) > 1 and not isinstance(args[1], tuple) else 0.   # a zero literal decodes as the zero arrow
    if op in ("scale", "scale_dip"):
        return (k*args[0][0], k*args[0][1])
    if op == "pack":
        return (args[0][0], args[1][0])
    if op == "switch":
        return args[1] if args[0][0] >= 0.5 else args[2]
    if op == "plus":
        return (args[0][0]+args[1][0], args[0][1]+args[1][1])
    if op == "times":
        return (args[0][0]*args[1][0], 0.)
    if op == "over":
        floor = args[2] if not isinstance(args[2], tuple) else 0.
        require(floor > 0, "over needs a positive floor k")
        return (args[0][0]/max(args[1][0], floor), 0.)
    if op == "max":
        return (max(args[0][0], args[1][0]), 0.)
    if op == "threshold":
        t, hi, lo = (a if not isinstance(a, tuple) else 0. for a in args[1:])
        return (hi if args[0][0] > t else lo, 0.)
    if op in ("shift", "shift_dip"):
        return (args[0][0]+k, args[0][1]+k if op == "shift" else 0.)
    if op == "clip":
        return (max(-k, min(k, args[0][0])), max(-k, min(k, args[0][1])))
    if op == "scale_xy":
        ky = args[2] if not isinstance(args[2], tuple) else 0.
        return (k*args[0][0], ky*args[0][1])
    if op == "clip_dip":
        return (max(-k, min(k, args[0][0])), 0.)
    require(op == "rotate", f"Unknown geometry {op}")
    (vx, vy), (ux, uy) = args
    ph = math.atan2(uy, ux)
    c, s = math.cos(ph), math.sin(ph)
    return (c*vx - s*vy, s*vx + c*vy)
LEGACY = {**FieldCompiler.operations, **RelayCompiler.operations}
RESERVED = {"copy", "strip", *ADAPTERS}


def part_operations(parts):
    """Operation name -> (input types, output type) for every part on the board."""
    require(isinstance(parts, dict) and parts, "A mixed board needs at least one part")
    ops = {}
    for key, part in parts.items():
        name(key)
        require(key not in RESERVED, f"Part name {key!r} is reserved")
        require(isinstance(part, dict) and "kernel" in part, f"{key}: expected a part with a kernel")
        if part["kernel"] == "strip":
            from .strip import load
            exported = load(part)
            ins, out = kernel_ports(exported)
            ops[key] = (tuple(ins), out)
            for s in exported.get("out_slices", ()):   # taps: a multi-output part's other outputs
                if s != exported["out_slice"]:
                    ops[tap_name(key, s)] = ((out,), out)
        else:
            require(key == part["kernel"] and key in LEGACY,
                    f"{key}: unknown kernel; the older kernels are keyed by their own names")
            ops[key] = LEGACY[key]
    return ops


def tap_name(key, slice_):
    return f"{key}@{slice_}"


def tap_of(op):
    """(part name, slice) for a tap operation `<part>@<slice>`, else None."""
    if "@" not in op:
        return None
    key, s = op.rsplit("@", 1)
    return key, int(s)


def compiler_for(parts, spec):
    ops = part_operations(parts)

    class MixedCompiler(FieldCompiler):
        types_allowed = {*WIDTH, GAIN}
        operations = {**ops, **ADAPTERS}

        @staticmethod
        def literal(value, type_):
            if type_ == GAIN:
                return scalar(value)
            return FieldCompiler.literal(value, type_)
    return MixedCompiler(dict(version=spec["version"], entry=spec["entry"], modules=spec["modules"], cases=[]))


def schedule(spec):
    keys(spec, ("version", "parts", "entry", "modules"), ("description",))
    compiler = compiler_for(spec["parts"], spec)
    program = compiler.build(prune_dead=True)
    require(GAIN not in compiler.types.values(),
            "A gain is a literal value at the operation that uses it, not a port or module input")
    require(all(kind in WIDTH for key in ("inputs", "outputs") for _, kind in program[key].values()),
            "Board inputs and outputs are arrows or dips; gains are constants inside the wiring")
    ops = {op for _, op, _ in program["steps"]}
    producers = {dest: op for dest, op, _ in program["steps"]}
    for _, op, links in program["steps"]:
        if tap_of(op):
            (src, delay, _), = links
            require(delay == 0 and producers.get(src) == tap_of(op)[0],
                    f"A tap {op} reads its own part's node on the same tick: wire it to a {tap_of(op)[0]} node's output, "
                    "with no delay")
    missing = set(spec["parts"]) - ops
    require(not missing, f"Mixed boards need every part on a live path; unused: {sorted(missing)}")
    require(program["depth"] <= 256, "Mixed boards support up to 255 ticks of delay")
    return program


def unit_spec(key, part):
    """The one-cell board that compiles a part's own weights."""
    args, result = part_operations({key: part})[key]
    inputs = {f"x{i}": kind for i, kind in enumerate(args)}
    node = dict(op="strip" if part["kernel"] == "strip" else key, inputs=["@"+k for k in inputs])
    mod = dict(inputs=inputs, nodes={"cell": node},
               outputs={"out": dict(type=result, source="cell.out")})
    return dict(version=1, part=part, entry="unit", modules={"unit": mod})


def compile_mixed(spec):
    program = schedule(spec)
    units = {key: compile_board(unit_spec(key, part)) for key, part in spec["parts"].items()}
    return dict(format="mixed-board-v1", descriptor=spec, program=program, units=units)


def validate(board):
    # Re-derive every slot and operation before using the schedule for code generation.
    from .artifacts import encode
    require(board["format"] == "mixed-board-v1", "Unknown mixed board")
    spec = board["descriptor"]
    require(encode(schedule(spec)) == encode(board["program"]), "Mixed schedule mismatch")
    keys(board["units"], tuple(spec["parts"]))
    for key, unit in board["units"].items():
        part = spec["parts"][key]
        source = unit_spec(key, part)
        program = compile_board(source)["program"]
        require(encode(program) == encode(unit["program"]), "Invalid kernel layout")
        require(all(unit["part"][k] == v for k, v in part.items()), "Part selection mismatch")


class MixedRunner:
    def __init__(self, board, *, cell_factory=FieldRunner):
        validate(board)
        self.program = board["program"]
        self.ports = {key: kernel_ports(unit["part"]) for key, unit in board["units"].items()}
        self.cells = {dest: cell_factory(board["units"][op])
                      for dest, op, _ in self.program["steps"] if op in board["units"]}
        self.reset()

    def reset(self):
        for cell in self.cells.values():
            cell.reset()
        self.tick = 0
        self.history = [[(0., 0.)] * len(self.program["names"])
                        for _ in range(self.program["depth"])]

    def step(self, row):
        p = self.program
        require(row.keys() == p["inputs"].keys(), "Mixed input ports differ")
        depth = p["depth"]
        frame = self.history[self.tick % depth]
        for k, (slot, kind) in p["inputs"].items():
            frame[slot] = vector(row[k], kind, k)
        for dest, op, links in p["steps"]:
            args = [(float(Fraction(init)) if init != "0" else (0., 0.)) if src < 0
                    else self.history[(self.tick-delay) % depth][src]
                    for src, delay, init in links]
            if op == "copy":
                value = args[0]
            elif tap_of(op):
                key, s = tap_of(op)
                value = self.cells[links[0][0]].tap(s)
            elif op in ADAPTERS:
                value = geometry(op, args)
            else:
                ins, out = self.ports[op]
                drives = {f"x{i}": a[0] if kind == "dip64" else a for i, (a, kind) in enumerate(zip(args, ins))}
                result = self.cells[dest].step(drives)["out"]
                value = (result, 0.) if out == "dip64" else tuple(result)
            frame[dest] = value
        self.tick += 1
        return {k: frame[s][0] if kind == "dip64" else list(frame[s])
                for k, (s, kind) in p["outputs"].items()}
