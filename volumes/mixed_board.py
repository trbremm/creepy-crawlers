"""Typed mixed schedules: several trained parts on one board, one weight set per part.

`parts` maps an operation name to a part. A strip part (`{"kernel": "strip", "id", "density"}`)
may take any name and gets the port types of its export; the two older kernels are keyed by
their own names (`shelf_relay`, `fly_field_adder`). Nodes use the part's name as their `op`.
Every part must contribute to a live output. Each node is its own instance with its own state."""
from .engine import keys, name, require
from .field_board import FieldCompiler, RelayCompiler, compile_board
from .portable import FieldRunner, kernel_ports, vector

DIP = "shelf_relay"
ADD = "fly_field_adder"
WIDTH = {"dip64": 1, "arrow64": 2}
ADAPTERS = {"dip_x": (("dip64",), "arrow64"), "dip_y": (("dip64",), "arrow64")}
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
        else:
            require(key == part["kernel"] and key in LEGACY,
                    f"{key}: unknown kernel; the older kernels are keyed by their own names")
            ops[key] = LEGACY[key]
    return ops


def compiler_for(parts, spec):
    ops = part_operations(parts)

    class MixedCompiler(FieldCompiler):
        types_allowed = set(WIDTH)
        operations = {**ops, **ADAPTERS}
    return MixedCompiler(dict(version=spec["version"], entry=spec["entry"], modules=spec["modules"], cases=[]))


def schedule(spec):
    keys(spec, ("version", "parts", "entry", "modules"), ("description",))
    program = compiler_for(spec["parts"], spec).build(prune_dead=True)
    ops = {op for _, op, _ in program["steps"]}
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
    def __init__(self, board):
        validate(board)
        self.program = board["program"]
        self.ports = {key: kernel_ports(unit["part"]) for key, unit in board["units"].items()}
        self.cells = {dest: FieldRunner(board["units"][op])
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
            args = [(0., 0.) if src < 0 else self.history[(self.tick-delay) % depth][src]
                    for src, delay, _ in links]
            if op == "dip_y":
                value = (0., args[0][0])
            elif op in ("copy", "dip_x"):
                value = args[0]
            else:
                ins, out = self.ports[op]
                drives = {f"x{i}": a[0] if kind == "dip64" else a for i, (a, kind) in enumerate(zip(args, ins))}
                result = self.cells[dest].step(drives)["out"]
                value = (result, 0.) if out == "dip64" else tuple(result)
            frame[dest] = value
        self.tick += 1
        return {k: frame[s][0] if kind == "dip64" else list(frame[s])
                for k, (s, kind) in p["outputs"].items()}
