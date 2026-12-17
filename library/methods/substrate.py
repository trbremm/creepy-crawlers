"""Search finite typed gate sets and lower paired trace operations to circuits."""
from copy import deepcopy
from functools import lru_cache
from itertools import combinations, product
import json
import operator
from pathlib import Path
from types import MappingProxyType

from . import primitive

PATH = Path(__file__).with_name("substrates") / "trace.json"
VERSION = "scalar-circuit-v1"
GATES = ("add", "less", "equal", "min", "not", "and", "or", "select")
FUNCTIONS = dict(zip(GATES, (operator.add, operator.lt, operator.eq, min, operator.not_,
                              operator.and_, operator.or_, lambda c, a, b: a if c else b), strict=True))
TARGETS = ("sum", "minimum", "less", "equal", "every", "any", "same")


def size(expr):
    return 1 + sum(map(size, expr[1:])) if isinstance(expr, list) else 0


@lru_cache(maxsize=None)
def closure(logic, comparisons):
    """Shortest expressions for each truth table. Each bit is one input case."""
    if comparisons is None:
        # Cases FF, FT, TF, TT.
        full = 15
        table = {12: "a", 10: "b"}
    else:
        # Cases a < b, a == b, a > b, with finite ordered inputs.
        full = 7
        table = {}
        if "less" in comparisons:
            table.update({1: ["less", "a", "b"], 4: ["less", "b", "a"]})
        if "equal" in comparisons:
            table[2] = ["equal", "a", "b"]
    table.update({0: False, full: True})
    costs = {bits: size(expr) for bits, expr in table.items()}
    changed = True
    while changed:
        changed = False
        for op in logic:
            arity = {"not": 1, "and": 2, "or": 2, "select": 3}[op]
            for args in product(tuple(table), repeat=arity):
                x = args[0]
                if op == "not":
                    bits = full ^ x
                elif op == "select":
                    bits = (x & args[1]) | ((full ^ x) & args[2])
                else:
                    bits = FUNCTIONS[op](*args)
                cost = 1 + sum(costs[a] for a in args)
                if bits not in costs or cost < costs[bits]:
                    costs[bits] = cost
                    table[bits] = [op, *(table[a] for a in args)]
                    changed = True
    return table


def solve(enabled):
    logic = tuple(g for g in GATES[4:] if g in enabled)
    predicates = closure(logic, tuple(g for g in ("less", "equal") if g in enabled))
    truth = closure(logic, None)
    outputs = {}
    for key, bits in (("every", 8), ("any", 14), ("same", 9)):
        if bits in truth:
            outputs[key] = truth[bits]
    for key, bits in (("less", 1), ("equal", 2)):
        if bits in predicates:
            outputs[key] = predicates[bits]
    if "add" in enabled:
        outputs["sum"] = ["add", "a", "b"]
    if "min" in enabled:
        outputs["minimum"] = ["min", "a", "b"]
    elif "select" in enabled:
        # Ties must preserve the first input, including its type and zero sign.
        choices = [["select", predicates[m], x, y] for m, x, y in ((4, "b", "a"), (3, "a", "b"))
                   if m in predicates]
        if choices:
            outputs["minimum"] = min(choices, key=size)
    return deepcopy(outputs)


def missing(enabled):
    return sorted(set(TARGETS) - solve(enabled).keys())


def derive(proposal):
    if proposal not in GATES:
        raise ValueError("Invalid substrate proposal")
    candidates = []
    for n in range(len(GATES)+1):
        for subset in combinations(GATES, n):
            circuits = solve(subset)
            if set(circuits) == set(TARGETS):
                candidates.append((n, sum(map(size, circuits.values())), proposal in subset, subset))
    _, cost, _, best = min(candidates)
    return dict(version=VERSION, proposal=proposal, proposal_loses=missing(set(GATES)-{proposal}),
                enabled=list(best), viable=len(candidates), cost=cost, circuits=solve(best),
                ablations={g: missing(set(best)-{g}) for g in best})


def compile_expr(expr):
    """Build closures only from the reconstructed grammar, never from model text."""
    if expr == "a":
        return lambda a, b: a
    if expr == "b":
        return lambda a, b: b
    if isinstance(expr, bool):
        return lambda a, b: expr
    op = FUNCTIONS[expr[0]]
    args = list(map(compile_expr, expr[1:]))
    if len(args) == 1:
        return lambda a, b: op(args[0](a, b))
    if len(args) == 2:
        return lambda a, b: op(args[0](a, b), args[1](a, b))
    return lambda a, b: op(args[0](a, b), args[1](a, b), args[2](a, b))


class Engine:
    """The host supplies iteration, typed inputs, buffers and indexed memory."""
    def __init__(self, gene):
        self.ops = MappingProxyType({name: compile_expr(tree) for name, tree in gene["circuits"].items()})

    def execute(self, machine, program, rows, k):
        if type(k) is not int or k not in primitive.GRIDS[program["name"]]:
            raise ValueError("Unsupported primitive strength")
        ops = self.ops
        direction, memory, fold = machine["policy"]
        mode, *terms = program["selector"]
        tests = [(ops[test], a, b) for test, a, b in (machine["tests"][t] for t in terms)]
        join, count, value = program["stages"]
        copies = {"unit": 1, "strength": k}[machine["counts"][count]]
        transform = machine["values"][value]
        scale = 1
        if transform != "x":
            for _ in range(k):
                scale = ops["sum"](scale, scale)
        end = ops["sum"](len(rows), -1)
        order = range(len(rows))
        origins, out = {}, []
        for i in order if direction == "forward" else reversed(order):
            row = rows[i]
            reg = dict(zero=0, position=i, end=end, strength=k, origin=origins.get(row, i))
            match = fold == "every"
            for test, a, b in tests:
                match = ops[fold](match, test(reg[a], reg[b]))
            passed = ops["same"](match, machine["modes"][mode])
            if ops["any"](memory == "input", passed):
                origins.setdefault(row, i)
            if passed:
                emitted = tuple(row) if transform == "x" else tuple(ops[transform](x, scale) for x in row)
                out.extend([emitted] * copies)
        buffers = {"in": rows, "out": out}
        return [row for part in machine["joins"][join].split("+") for row in buffers[part]]


def audit(engine):
    """Use direct independent references, including boundary values and ties."""
    ops = engine.ops
    for a, b in product((False, True), repeat=2):
        for key, expected in (("every", a and b), ("any", a or b), ("same", a == b)):
            if ops[key](a, b) is not expected:
                raise ValueError(f"Incorrect substrate truth table for {key}")
    values = (-2**80, -1.25, -0.0, 0, 0.0, 1, 1., 1.125, 2**53, 2**53+1, 2**80)
    for a, b in product(values, repeat=2):
        for key, expected in (("sum", a+b), ("minimum", min(a, b)),
                              ("less", a < b), ("equal", a == b)):
            got = ops[key](a, b)
            if type(got) is not type(expected) or repr(got) != repr(expected):
                raise ValueError(f"Incorrect substrate output for {key}")


@lru_cache(maxsize=2)
def _checked(text):
    gene = json.loads(text)
    if not isinstance(gene, dict):
        raise ValueError("Invalid substrate genome")
    expected = derive(gene.get("proposal"))
    if json.dumps(gene, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("Altered or stale substrate genome")
    engine = Engine(expected)
    audit(engine)
    return engine


def _read(ask):
    if PATH.is_symlink() or PATH.parent.is_symlink():
        raise ValueError("Redirected substrate shelf")
    if PATH.exists():
        return PATH.read_text(encoding="utf8")
    if not ask:
        raise ValueError("Missing scalar substrate. Run methods --substrate --grow")
    proposal = ask("Which single gate would you try removing first? Return one gate name.",
                   "Support numeric sum, minimum, equality, order, Boolean conjunction, "
                   "disjunction and equivalence. select chooses one of two inputs.",
                   12, grammar="root ::= " + " | ".join(map(json.dumps, GATES))).strip()
    gene = derive(proposal)
    text = json.dumps(gene, indent=2) + "\n"
    _checked(text)
    PATH.parent.mkdir(exist_ok=True)
    with PATH.open("x", encoding="utf8", newline="\n") as out:
        out.write(text)
    return text


def load(ask=None):
    text = _read(ask)
    _checked(text)
    return json.loads(text)


def engine(ask=None):
    return _checked(_read(ask))
