"""Grow a bounded numeric expression, compare it with Python and replay it on use."""
import json
from itertools import permutations, product
import math
import operator
from pathlib import Path
import random
import subprocess

from .toy import digest

SHELF = Path(__file__).resolve().parents[1] / "library/compiler"
VERSION = "scalar-rule-v1"
# Reference operations are independent of the target grammar. No user-defined call runs.
MATH = {"atan", "atan2", "ceil", "copysign", "cosh", "degrees", "fabs", "floor",
        "hypot", "log1p", "radians", "sinh", "trunc"}
NUMPY = {"arctan", "arctan2", "ceil", "copysign", "cosh", "deg2rad", "degrees", "floor",
         "hypot", "log1p", "rad2deg", "radians", "remainder", "sinh", "square", "trunc", "where"}
ARITIES = {"atan2": 2, "arctan2": 2, "copysign": 2, "hypot": 2, "remainder": 2, "where": 3}
INFIX = {"add": "+", "sub": "-", "mul": "*", "div": "/", "rem": "%"}
MATH_JS = {"abs", "sign", "floor", "ceil", "trunc", "atan", "sinh", "cosh",
           "log1p", "sqrt", "hypot", "atan2", "min", "max"}
FAMILIES = ("direct", "combine", "select", "correct")


def oracle(symbol, arity):
    if symbol == "operator.mod" and arity == 2:
        return operator.mod
    module, _, name = symbol.partition(".")
    if arity == ARITIES.get(name, 1):
        if module == "math" and name in MATH:
            return getattr(math, name)
        if module == "np" and name in NUMPY:
            import numpy as np
            return getattr(np, name)
    raise ValueError(f"No trusted scalar reference for {symbol}/{arity}. Cannot verify a new rule")


def emit(tree, args, depth=0):
    """Emit only tokens from the grammar. Never interpolate a model or shelf string."""
    if depth > 6:
        raise ValueError("Rule exceeds depth limit")
    if type(tree) is int and 0 <= tree < len(args):
        return "(" + args[tree] + ")"
    if tree == "pi":
        return "Math.PI"
    if tree == "halfturn":
        return "180"
    if not isinstance(tree, list) or not tree or not isinstance(tree[0], str):
        raise ValueError("Invalid compiler gene")
    op = tree[0]
    values = [emit(child, args, depth+1) for child in tree[1:]]
    if op in INFIX and len(values) == 2:
        return f"({values[0]} {INFIX[op]} {values[1]})"
    if op in MATH_JS and len(values) == (2 if op in ("atan2", "hypot", "min", "max") else 1):
        return f"Math.{op}({', '.join(values)})"
    if op == "choose" and len(values) == 3:
        return f"({values[0]} ? {values[1]} : {values[2]})"
    if op == "opposite" and len(values) == 2:
        return f"(Math.sign({values[0]}) * Math.sign({values[1]}) < 0)"
    raise ValueError("Unknown compiler instruction or wrong arity")


def proposals(family, arity):
    slots = range(arity)
    if family == "direct":
        for op in sorted(MATH_JS - {"atan2", "hypot", "min", "max"}):
            for i in slots:
                yield [op, i]
        for op in [*INFIX, "min", "max", "atan2", "hypot"]:
            for a, b in product(slots, repeat=2):
                yield [op, a, b]
    if family == "select":
        for order in permutations(slots, 3):
            yield ["choose", *order]
    if family == "combine":
        for i in slots:
            for a, b in permutations(("pi", "halfturn")):
                yield ["mul", i, ["div", a, b]]
        for a, b in permutations(slots, 2):
            yield ["mul", ["abs", a], ["sign", b]]
            yield ["sqrt", ["add", ["mul", a, a], ["mul", b, b]]]
    if family == "correct":
        for a, b in permutations(slots, 2):
            for op, correction in product(INFIX, ("add", "sub")):
                raw = [op, a, b]
                yield ["choose", ["opposite", raw, b], [correction, raw, b], raw]


def examples(symbol, arity, held):
    reference = oracle(symbol, arity)
    rng = random.Random(6317)
    if held:
        values = [-13, -2.25, -.125, 0, .1, 1, 2.5, 37]
        rows = [r for r in product(values, repeat=arity) if any(r)]
        # Keep the all-zero row for training only.
        if arity != 2:
            rows.append(tuple(1e-6 for _ in range(arity)))
        rows += [tuple(rng.uniform(-9, 9) for _ in range(arity)) for _ in range(64)]
    else:
        values = (-3, -1.5, 0, .75, 2) if arity == 1 else (-3, 0, 2)
        rows = list(product(values, repeat=arity))
    pairs = []
    for row in rows:
        try:
            if symbol in ("operator.mod", "np.remainder") and not row[1]:
                continue
            if symbol.endswith(".log1p") and row[0] <= -1:
                continue
            value = float(reference(*row))
        except (ValueError, OverflowError, ZeroDivisionError):
            continue
        if math.isfinite(value):
            pairs.append([row, value])
    return pairs


def compare(trees, pairs, arity):
    args = [f"v[{i}]" for i in range(arity)]
    funcs = ",\n".join("v=>" + emit(tree, args) for tree in trees)
    code = "const trials=" + json.dumps(pairs, allow_nan=False) + ";\nconst functions=[" + funcs + """ ];
console.log(JSON.stringify(functions.map(f=>trials.findIndex(([v,y])=>{
  const got=f(v);
  return !Number.isFinite(got) || Math.abs(got-y)>1e-12*Math.max(1,Math.abs(y));
}))));
"""
    result = subprocess.run(["node", "-"], input=code, text=True, capture_output=True, timeout=10)
    if result.returncode:
        raise ValueError("Node compiler probe failed: " + result.stderr[:180])
    return json.loads(result.stdout)


def verify(rule, symbol, arity):
    if (not isinstance(rule, dict) or set(rule) != {"version", "symbol", "arity", "hive_first", "family", "expression", "counts"}
            or not isinstance(rule["counts"], list) or len(rule["counts"]) != 2):
        raise ValueError("Malformed compiler rule")
    if (rule.get("version") != VERSION or rule.get("symbol") != symbol or rule.get("arity") != arity
            or rule.get("family") not in FAMILIES or rule.get("hive_first") not in FAMILIES):
        raise ValueError("Compiler rule identity mismatch")
    tree = rule["expression"]
    if tree not in list(proposals(rule["family"], arity)):
        raise ValueError("Compiler expression outside the search grammar")
    for held in (False, True):
        pairs = examples(symbol, arity, held)
        bad, control = compare([tree, 0], pairs, arity)
        if bad >= 0 or control < 0:
            raise ValueError(f"Rule {symbol} failed replay or control")
        if rule["counts"][int(held)] != len(pairs):
            raise ValueError("Stale compiler evidence")


def grow(symbol, arity, ask, probe=None):
    train = examples(symbol, arity, False)
    context = dict(operation=symbol, samples=train[:9])
    if probe:
        context["measurement"] = probe(symbol, [list(x)+[y] for x, y in train])
    first = ask("Choose which expression family to search first. direct uses one operation, "
                "combine composes operations, select chooses a branch, correct repairs a sign. "
                "Respond with the family only.", json.dumps(context),
                10, grammar="root ::= " + " | ".join(map(json.dumps, FAMILIES))).strip()
    if first not in FAMILIES:
        raise ValueError("Invalid compiler search plan from hive")
    for family in sorted(FAMILIES, key=lambda x: x != first):
        candidates = list(proposals(family, arity))
        if not candidates:
            continue
        failures = compare(candidates, train, arity)
        if -1 not in failures:
            continue
        tree = candidates[failures.index(-1)]
        rule = dict(version=VERSION, symbol=symbol, arity=arity, hive_first=first,
                    family=family, expression=tree, counts=[len(train), len(examples(symbol, arity, True))])
        verify(rule, symbol, arity)
        return rule
    raise ValueError(f"No expression reproduced {symbol}. No rule added")


class Compiler:
    """Stage successful discoveries until the surrounding compilation succeeds."""
    def __init__(self, ask=None, shelf=None, probe=None):
        self.probe = probe
        self.ask = ask
        self.shelf = SHELF if shelf is None else Path(shelf)
        self.rules = {}
        self.pending = {}
        self.used = {}

    def lower(self, symbol, args):
        n = len(args)
        oracle(symbol, n)
        key = f"{symbol}-{n}"
        if key not in self.rules:
            path = self.shelf / (key + ".json")
            if path.is_symlink() or self.shelf.is_symlink():
                raise ValueError("Refusing redirected compiler shelf")
            if path.is_file():
                rule = json.loads(path.read_text(encoding="utf8"))
                verify(rule, symbol, n)
            elif self.ask:
                rule = grow(symbol, n, self.ask, self.probe)
                self.pending[path] = json.dumps(rule, indent=2) + "\n"
            else:
                raise ValueError(f"Missing compiler rule {key}. Repeat with --grow")
            self.rules[key] = rule
            self.used[key] = digest(json.dumps(rule, sort_keys=True))
        return emit(self.rules[key]["expression"], args)
