"""Infer a trace interpreter from black-box programs. No generated Python."""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache, partial
import hashlib
from itertools import permutations, product
import json
import operator
from pathlib import Path

from . import primitive, substrate

PATH = Path(__file__).with_name("interpreters") / "trace.json"
VERSION = "trace-machine-v1"
POLICIES = (("forward", "backward"), ("input", "accepted"), ("every", "any"))
REGISTERS = ("zero", "position", "end", "strength", "origin")
COMPARE = {"equal": operator.eq, "less": operator.lt}
VALUES = {"x": lambda x, k: x, "sum": lambda x, k: x + 2**k,
          "minimum": lambda x, k: min(x, 2**k)}
COUNTS = ("unit", "strength")
JOINS = ("out", "out+in", "in+out")
TRAIN = [
    ([(2, 9), (3, 5), (2, 9), (-1, 6), (3, 5), (2, 9)], 2),
    ([(7, -2), (7, -2), (4, 3), (0, 7), (0, 7), (6, 8), (9, 8)], 4),
    ([(3, 0)], 1),
]


def probe(selector, stages):
    # Echo admits 1, 2 and 4. The name only supplies the strength grid.
    return dict(name="echo", selector=selector, stages=stages)


def baseline(machine, program, rows, k):
    """Previous executor for direct experimental comparisons only."""
    if type(k) is not int or k not in primitive.GRIDS[program["name"]]:
        raise ValueError("Unsupported primitive strength")
    direction, memory, fold = machine["policy"]
    mode, *terms = program["selector"]
    tests = [machine["tests"][t] for t in terms]
    polarity = machine["modes"][mode]
    join, count, value = program["stages"]
    op = VALUES[machine["values"][value]]
    copies = {"unit": 1, "strength": k}[machine["counts"][count]]
    combine = {"every": all, "any": any}[fold]
    order = range(len(rows))
    origins = {}
    out = []
    for i in order if direction == "forward" else reversed(order):
        row = rows[i]
        reg = dict(zero=0, position=i, end=len(rows)-1, strength=k, origin=origins.get(row, i))
        passed = combine(COMPARE[cmp](reg[a], reg[b]) for cmp, a, b in tests) == polarity
        if memory == "input" or passed:
            origins.setdefault(row, i)
        if passed:
            out.extend([tuple(op(x, k) for x in row)] * copies)
    buffers = {"in": rows, "out": out}
    return [row for part in machine["joins"][join].split("+") for row in buffers[part]]


def execute(machine, program, rows, k):
    return substrate.engine().execute(machine, program, rows, k)


def stages():
    for joins, counts, values in product(permutations(JOINS), permutations(COUNTS), permutations(VALUES)):
        yield {key: dict(zip(tokens, mapping, strict=True))
               for key, tokens, mapping in zip(("joins", "counts", "values"),
                                               primitive.STAGES, (joins, counts, values), strict=True)}


def training(machine, teacher, run):
    """Identify stage wiring, then isolate one predicate at a time."""
    selectors = list(primitive.selectors())
    empty = selectors[0]
    machine["modes"] = {empty[0]: True}
    machine["tests"] = {}
    trials = [(probe(empty, s), r, k) for s in product(*primitive.STAGES) for r, k in TRAIN]
    labels = [(p, r, k, teacher(p, r, k)) for p, r, k in trials]
    for wiring in stages():
        machine.update(wiring)
        if all(run(machine, p, r, k) == expected for p, r, k, expected in labels):
            break
    else:
        return False

    neutral = [next(t for t, op in machine[key].items() if op == target)
               for key, target in zip(("joins", "counts", "values"), ("out", "unit", "x"))]
    modes = sorted({s[0] for s in selectors if len(s) > 1})
    probes = [(probe(s, neutral), r, k) for s in selectors for r, k in TRAIN]
    labels = [(p, r, k, teacher(p, r, k)) for p, r, k in probes]
    for signs in permutations((True, False)):
        machine["modes"].update(zip(modes, signs))
        for term in primitive.ATOMS:
            single = [case for case in labels if case[0]["selector"][1:] == [term]]
            for expr in product(COMPARE, REGISTERS, REGISTERS):
                machine["tests"][term] = list(expr)
                if all(run(machine, p, r, k) == expected for p, r, k, expected in single):
                    break
            else:
                break
        else:
            if all(run(machine, p, r, k) == expected for p, r, k, expected in labels):
                return True
    return False


def grow(ask, teacher):
    def choice(options):
        return "(" + " | ".join(map(json.dumps, options)) + ")"

    proposal = ask("Choose how to execute trace filters. Return three words. forward or backward "
                   "traversal, input or accepted rows for memory, every or any for combining tests.",
                   "A row seen earlier in the input counts even if filtered out. Preserve order. "
                   "A row matches only when all specified conditions hold.", 16,
                   grammar='root ::= ' + ' " " '.join(map(choice, POLICIES))).strip().split()
    if tuple(proposal) not in product(*POLICIES):
        raise ValueError("Invalid hive interpreter proposal")
    run = substrate.engine(ask).execute
    for policy in [proposal, *map(list, product(*POLICIES))]:
        machine = dict(version=VERSION, proposal=proposal, policy=policy)
        if training(machine, teacher, run):
            return machine
    raise ValueError("No compatible trace interpreter")


def fingerprint(run):
    """Exercise all 918 programs, including combinations absent from the source shelf."""
    digest = hashlib.sha256()
    cases = [([], 1), ([(0, 8), (9, -1), (0, 8), (9, -1), (3, 5)], 2),
             ([(6, 7), (0, 3), (4, 2), (18, 30), (18, 30), (6, 7)], 4)]
    for selector, stage in product(primitive.selectors(), product(*primitive.STAGES)):
        for rows, k in cases:
            result = run(probe(selector, stage), rows, k)
            digest.update(json.dumps(result, allow_nan=False, separators=(",", ":")).encode())
            digest.update(b"\n")
    return digest.hexdigest()

# Computed once with the 0cb6a98c interpreter, outside the mutable shelf.
EXPECTED = "8085d8d6cf330cf401714c27b17a7c99a845d3ae6fc362ce1e319d2738be46e6"


def validate(machine, engine=None):
    if (not isinstance(machine, dict)
            or set(machine) != {"version", "proposal", "policy", "tests", "modes", "joins", "values", "counts"}
            or machine["version"] != VERSION
            or any(machine[key] not in map(list, product(*POLICIES)) for key in ("proposal", "policy"))
            or not isinstance(machine["modes"], dict)
            or set(machine["modes"]) != {s[0] for s in primitive.selectors()}
            or any(type(v) is not bool for v in machine["modes"].values())
            or not isinstance(machine["tests"], dict) or set(machine["tests"]) != set(primitive.ATOMS)
            or any(expr not in map(list, product(COMPARE, REGISTERS, REGISTERS))
                   for expr in machine["tests"].values())
            or {k: machine[k] for k in ("joins", "counts", "values")} not in stages()):
        raise ValueError("Invalid trace interpreter genome")
    if fingerprint(partial((engine or substrate.engine()).execute, machine)) != EXPECTED:
        raise ValueError("Trace interpreter failed independent replay")


@lru_cache(maxsize=2)
def _checked(text, engine):
    validate(json.loads(text), engine)


def load(ask=None, *, engine=None):
    if PATH.is_symlink() or PATH.parent.is_symlink():
        raise ValueError("Redirected interpreter shelf")
    if PATH.exists():
        text = PATH.read_text(encoding="utf8")
        _checked(text, engine or substrate.engine(ask))
        return json.loads(text)
    if not ask:
        raise ValueError("Missing interpreter. Run methods --interpreter --grow")
    machine = grow(ask, primitive.teacher)
    text = json.dumps(machine, indent=2) + "\n"
    _checked(text, engine or substrate.engine(ask))
    PATH.parent.mkdir(exist_ok=True)
    with PATH.open("x", encoding="utf8", newline="\n") as out:
        out.write(text)
    return machine

# Reuse one audited machine inside an outer search, never between shelf reads.
_active = ContextVar("trace_runner", default=None)


def runner(ask=None):
    if _active.get() is not None:
        return _active.get()
    engine = substrate.engine(ask)
    return partial(engine.execute, load(ask, engine=engine))


@contextmanager
def session(ask=None):
    token = _active.set(runner(ask))
    try:
        yield
    finally:
        _active.reset(token)
