"""Typed mixed schedules with one trained weight set per kernel."""
from .engine import keys, require
from .field_board import FieldCompiler, RelayCompiler, compile_board
from .portable import FieldRunner, vector

DIP = "shelf_relay"
ADD = "fly_field_adder"
WIDTH = {"dip64": 1, "arrow64": 2}


class MixedCompiler(FieldCompiler):
    types_allowed = set(WIDTH)
    operations = {**FieldCompiler.operations, **RelayCompiler.operations,
                  "dip_x": (("dip64",), "arrow64"), "dip_y": (("dip64",), "arrow64")}


def schedule(spec):
    keys(spec, ("version", "parts", "entry", "modules"))
    keys(spec["parts"], (DIP, ADD))
    compiler = MixedCompiler(dict(version=spec["version"], entry=spec["entry"],
                                  modules=spec["modules"], cases=[]))
    program = compiler.build(prune_dead=True)
    ops = {op for _, op, _ in program["steps"]}
    require({DIP, ADD} <= ops, "Mixed boards need both trained kernels on live paths")
    require(program["depth"] <= 256, "Mixed boards support up to 255 ticks of delay")
    return program


def unit_spec(op, part):
    require(part["kernel"] == op, "Part kernel mismatch")
    args, result = MixedCompiler.operations[op]
    inputs = {f"x{i}": kind for i, kind in enumerate(args)}
    node = dict(op=op, inputs=["@"+k for k in inputs])
    mod = dict(inputs=inputs, nodes={"cell": node},
               outputs={"out": dict(type=result, source="cell.out")})
    return dict(version=1, part=part, entry="unit", modules={"unit": mod})


def compile_mixed(spec):
    program = schedule(spec)
    units = {op: compile_board(unit_spec(op, spec["parts"][op])) for op in (DIP, ADD)}
    return dict(format="mixed-board-v1", descriptor=spec, program=program, units=units)


def validate(board):
    # Re-derive every slot and operation before using the schedule for code generation.
    from .artifacts import encode
    require(board["format"] == "mixed-board-v1", "Unknown mixed board")
    spec = board["descriptor"]
    require(encode(schedule(spec)) == encode(board["program"]), "Mixed schedule mismatch")
    keys(board["units"], (DIP, ADD))
    for op, unit in board["units"].items():
        part = spec["parts"][op]
        source = unit_spec(op, part)
        program = MixedCompiler(dict(version=1, modules=source["modules"], entry="unit",
                                     cases=[])).build(prune_dead=True)
        require(encode(program) == encode(unit["program"]), "Invalid kernel layout")
        require(all(unit["part"][k] == v for k, v in part.items()), "Part selection mismatch")


class MixedRunner:
    def __init__(self, board, *, cell_factory=FieldRunner):
        validate(board)
        self.program = board["program"]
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
            args = [(0., 0.) if src < 0 else self.history[(self.tick-delay) % depth][src]
                    for src, delay, _ in links]
            if op == "dip_y":
                value = (0., args[0][0])
            elif op in ("copy", "dip_x"):
                value = args[0]
            else:
                drives = {"x0": args[0][0]} if op == DIP else dict(zip(("x0", "x1"), args))
                result = self.cells[dest].step(drives)["out"]
                value = (result, 0.) if op == DIP else tuple(result)
            frame[dest] = value
        self.tick += 1
        return {k: frame[s][0] if kind == "dip64" else list(frame[s])
                for k, (s, kind) in p["outputs"].items()}
