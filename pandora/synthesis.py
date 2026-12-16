"""Bounded programming by example. Only built-in operations see the example data."""
from dataclasses import dataclass
import ast
import builtins
import json
import keyword
import operator as op
import re


@dataclass(frozen=True)
class Rule:
    inputs: str
    pattern: str
    apply: object


# A rule describes one operation, never a target program.
RULES = {}


def rule(types, pattern, fn):
    if pattern in RULES:
        raise ValueError(f"Duplicate operation {pattern}")
    RULES[pattern] = Rule(types, pattern, fn)


rule("i", "(-{0})", op.neg)
rule("i", "abs({0})", abs)
rule("i", "({0} ** 2)", lambda x: x*x)
rule("i", "str({0})", str)
rule("b", "(not {0})", op.not_)
for method in ("strip", "lower", "upper", "title", "split", "isdigit"):
    rule("s", "{0}." + method + "()", getattr(str, method))
for sep in ("-", "_", " ", ""):
    rule("w", repr(sep) + ".join({0})", sep.join)
rule("s", "int({0})", int)
rule("l", "sum({0})", sum)
rule("l", "min({0})", min)
rule("l", "max({0})", max)
for expr, transform in [("abs(v)", abs), ("v * v", lambda v: v*v), ("-v", op.neg)]:
    rule("l", "[" + expr + " for v in {0}]", lambda xs, f=transform: list(map(f, xs)))
for expr, test in [("v > 0", lambda v: v > 0), ("v < 0", lambda v: v < 0),
                   ("v % 2", lambda v: v % 2), ("v % 2 == 0", lambda v: not v % 2)]:
    rule("l", "[v for v in {0} if " + expr + "]", lambda xs, f=test: list(filter(f, xs)))
for pattern, fn in [
        ("len({0})", len), ("{0}[::-1]", lambda x: x[::-1]),
        ("{0}[0]", lambda x: x[0]), ("{0}[-1]", lambda x: x[-1]),
        ("{0}[1:]", lambda x: x[1:]), ("{0}[:-1]", lambda x: x[:-1]),
        ("sorted({0})", sorted), ("list(dict.fromkeys({0}))", lambda x: list(dict.fromkeys(x)))]:
    rule("q", pattern, fn)
for symbol, fn in [("+", op.add), ("-", op.sub), ("*", op.mul), ("//", op.floordiv),
                   ("%", op.mod), ("<", op.lt), (">", op.gt)]:
    rule("ii", "({0} " + symbol + " {1})", fn)
rule("aa", "({0} == {1})", op.eq)
rule("qq", "({0}+{1})", op.add)
rule("qi", "{0}[:{1}]", lambda x, y: x[:y])
rule("qi", "{0}[{1}:]", lambda x, y: x[y:])
rule("ss", "{0}.startswith({1})", str.startswith)
rule("ss", "({1} in {0})", op.contains)
rule("bb", "({0} and {1})", lambda x, y: x and y)
rule("bb", "({0} or {1})", lambda x, y: x or y)


def kind(x):
    if type(x) is bool:
        return "b"
    if type(x) is int and abs(x) <= 10**9:
        return "i"
    if type(x) is str and len(x) <= 256:
        return "s"
    if type(x) is list and len(x) <= 64:
        if not x:
            return "e"
        if all(type(v) is int and abs(v) <= 10**9 for v in x):
            return "l"
        if all(type(v) is str and len(v) <= 256 for v in x):
            return "w"
    raise ValueError("Use small integers, booleans, strings or flat lists of integers or strings.")


def column(values):
    types = {kind(v) for v in values}
    if "l" in types or "w" in types:
        types.discard("e")
    if len(types) != 1:
        raise ValueError("Keep the type of each argument and result consistent.")
    return types.pop()


def parse(signature, examples):
    m = re.fullmatch(r"([a-zA-Z_]\w*)\s*\(([^()]*)\)", signature.strip(), re.ASCII)
    if not m:
        raise ValueError("Use a signature like price(x, y).")
    name = m[1]
    args = [x.strip() for x in m[2].split(",")]
    names = [name, *args]
    if (len(args) > 3 or len(set(names)) != len(names) or
            any(not x.isascii() or not x.isidentifier() or keyword.iskeyword(x)
                or hasattr(builtins, x) or x.startswith("__") for x in names)):
        raise ValueError("Use distinct simple names, 1–3 arguments and no Python builtins.")
    rows = []
    if len(examples) > 16000:
        raise ValueError("Shorten the examples.")
    decoder = json.JSONDecoder()
    for i, line in enumerate(examples.splitlines(), 1):
        if not line.strip():
            continue
        try:
            line = line.strip()
            inputs, end = decoder.raw_decode(line)
            rest = line[end:].lstrip()
            if not rest.startswith("->") or type(inputs) is not list or len(inputs) != len(args):
                raise ValueError
            result = json.loads(rest[2:])
        except (ValueError, RecursionError):
            raise ValueError(f"Line {i} needs a JSON argument array -> result.") from None
        for v in [*inputs, result]:
            kind(v)
        rows.append((inputs, result))
    if not 2 <= len(rows) <= 24:
        raise ValueError("Give 2–24 examples.")
    for values in zip(*(xs + [y] for xs, y in rows)):
        column(values)
    if len({repr(xs) for xs, _ in rows}) != len(rows):
        raise ValueError("Use each input only once.")
    return name, args, rows


@dataclass
class Candidate:
    values: tuple
    tree: object
    dtype: str


@dataclass
class Solution:
    code: str
    expression: str
    attempts: int
    size: int
    tree: object
    used: tuple


def expand(tree, inputs, render=False):
    """Interpret or print a tree from known operators only."""
    if type(tree) is int:
        return inputs[tree]
    if type(tree) is str and tree in ("0", "1", "2"):
        return tree if render else int(tree)
    pattern, *children = tree
    if pattern == "map":
        source = expand(children[1], inputs, render)
        if render:
            body = expand(children[0], ["v"], True)
            return f"[{body} for v in {source}]"
        result = [expand(children[0], [x]) for x in source]
        kind(result)
        return result
    r = RULES[pattern]
    parts = [expand(child, inputs, render) for child in children]
    if render:
        return pattern.format(*parts)
    result = r.apply(*parts)
    kind(result)
    return result


def substitute(tree, child):
    if type(tree) is int:
        return child
    if isinstance(tree, list):
        if tree[0] == "map":
            return ["map", tree[1], substitute(tree[2], child)]
        return [tree[0], *(substitute(t, child) for t in tree[1:])]
    return tree


def solve(signature, examples, memory=(), max_size=7, budget=60000):
    name, args, rows = parse(signature, examples)
    target = tuple(y for _, y in rows)
    goal = column(target)
    layers = [[] for _ in range(max_size + 1)]
    seen = set()
    attempts = 0
    rules = list(RULES.values())
    # Keep purely numeric tasks in arithmetic. Formatting an integer creates
    # a large unrelated family of substrings and lists of digits.
    if goal in "ib" and all(column(xs) in "ib" for xs in zip(*(x for x, _ in rows))):
        rules = [r for r in rules if r.pattern != "str({0})"]
    macros = {}
    for label, dtype, tree in memory:
        if len(json.dumps(tree)) <= 2048:
            macros[label] = tree
            rules.insert(0, Rule(dtype, label, None))
            if dtype in "is":
                rules.insert(0, Rule({"i": "l", "s": "w"}[dtype], label, "map"))

    def candidates(size):
        if size == 1:
            for i, arg in enumerate(args):
                yield arg, tuple(xs[i] for xs, _ in rows), i, ()
            for n in range(3):
                yield str(n), (n,) * len(rows), str(n), ()
            return
        for r in rules:
            for left in range(1, size) if len(r.inputs) == 2 else [size - 1]:
                right = size - 1 - left
                if len(r.inputs) == 2 and not right:
                    continue
                for a, used in layers[left]:
                    if not accepts(r.inputs[0], a.dtype):
                        continue
                    if len(r.inputs) == 1:
                        yield r, (a,), None, used
                    else:
                        for b, more in layers[right]:
                            if accepts(r.inputs[1], b.dtype):
                                yield r, (a, b), None, used + more

    def accepts(slot, dtype):
        return slot == "a" or slot == dtype or (slot == "q" and dtype in "slwe")

    for size in range(1, max_size + 1):
        for head, values, tree, used in candidates(size):
            if attempts >= budget:
                raise ValueError(f"No fit within {budget:,} attempts. Try a smaller step.")
            attempts += 1
            try:
                if tree is None and head.apply == "map":
                    a, = values
                    body = macros[head.pattern]
                    tree = ["map", body, a.tree]
                    values = tuple([expand(body, [x]) for x in xs] for xs in a.values)
                    used += (head.pattern,)
                elif tree is None and head.apply is None:
                    a, = values
                    tree = substitute(macros[head.pattern], a.tree)
                    if len(json.dumps(tree)) > 2048:
                        continue
                    values = tuple(expand(macros[head.pattern], [v]) for v in a.values)
                    used += (head.pattern,)
                elif tree is None:
                    tree = [head.pattern, *(a.tree for a in values)]
                    values = tuple(head.apply(*vs) for vs in zip(*(a.values for a in values)))
                dtype = column(values)
            except (ArithmeticError, ValueError, TypeError, IndexError, KeyError):
                continue
            key = dtype, tuple(tuple(v) if type(v) is list else v for v in values)
            if key in seen:
                continue
            seen.add(key)
            if dtype == goal and values == target:
                text = expand(tree, args, True)
                expr = ast.unparse(ast.parse(text, mode="eval"))
                call = f"{name}({', '.join(args)})"
                checks = [f"    assert {name}(*{xs!r}) == {y!r}" for xs, y in rows]
                code = (f"def {call}:\n    return {expr}\n\n\nif __name__ == '__main__':\n"
                        + "\n".join(checks) + f"\n    print('Passed {len(rows)} examples')\n")
                compile(code, "<monkeys>", "exec")
                return Solution(code, expr, attempts, size, tree, used)
            layers[size].append((Candidate(values, tree, dtype), used))
    raise ValueError(f"No fit through size {max_size} ({attempts:,} attempts).")
