"""A small typed language for inspecting hive conditions. No effects or eval."""
from itertools import product
import re
from .grammar import Grammar

RULES = [
    ["expr", "let", "id", "=", "expr", "in", "expr"], ["expr", "imp"],
    ["imp", "disj", "->", "imp"], ["imp", "disj"],
    ["disj", "disj", "|", "conj"], ["disj", "conj"],
    ["conj", "conj", "&", "eq"], ["conj", "eq"],
    ["eq", "unit", "==", "unit"], ["eq", "unit"],
    ["unit", "!", "unit"], ["unit", "(", "expr", ")"],
    ["unit", "id"], ["unit", "num"], ["unit", "true"], ["unit", "false"]]
LANG = Grammar(RULES)
LEX = re.compile(r"\s+|[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*|[0-9]+|->|==|[=()!&|]")


def lex(text):
    if len(text) > 4096:
        raise ValueError("Source exceeds 4096 characters")
    pos, tokens = 0, []
    while pos < len(text):
        match = LEX.match(text, pos)
        if not match:
            raise ValueError(f"Unknown character at offset {pos}")
        word = match[0]
        if not word.isspace():
            kind = word if word in LANG.tokens and word not in ("id", "num") else (
                "num" if word.isdigit() else "id")
            tokens.append((kind, word, pos))
        pos = match.end()
    if len(tokens) > 128:
        raise ValueError("School limit is 128 tokens")
    return tokens


def syntax(tree, tokens):
    """Collapse grammar scaffolding into a compact, named expression tree."""
    rule, *c = tree
    if rule == 1:
        return ["let", tokens[c[1]][1], syntax(c[3], tokens), syntax(c[5], tokens)]
    if rule in (2, 4, 6, 8, 10):
        return syntax(c[0], tokens)
    if rule == 12:
        return syntax(c[1], tokens)
    if rule >= 13:
        return tokens[c[0]][1]
    if rule == 11:
        return ["!", syntax(c[1], tokens)]
    return [tokens[c[1]][1], syntax(c[0], tokens), syntax(c[2], tokens)]


def lower(tree, tokens, types=None):
    """Check a concrete tree, resolve local names and emit typed register instructions."""
    code, symbols, cursor = [], {}, 0

    def emit(op, kind, *args):
        code.append([op, kind, *args])
        return len(code)-1

    def check(node, symbol):
        nonlocal cursor
        if symbol in LANG.tokens:
            if node != cursor or cursor >= len(tokens) or tokens[cursor][0] != symbol:
                raise ValueError("Invalid terminal in parse")
            cursor += 1
            return
        if not isinstance(node, list) or not node or node[0] not in range(1, len(LANG.rules)):
            raise ValueError("Invalid reduction")
        lhs, rhs = LANG.rules[node[0]]
        if lhs != symbol or len(node) != len(rhs)+1:
            raise ValueError("Rule mismatch")
        for sub, sym in zip(node[1:], rhs, strict=True):
            check(sub, sym)

    def visit(node, env):
        rule, *c = node
        if rule == 1:
            value = visit(c[3], env)
            return visit(c[5], {**env, tokens[c[1]][1]: value})
        if rule in (2, 4, 6, 8, 10):
            return visit(c[0], env)
        if rule == 12:
            return visit(c[1], env)
        if rule >= 13:
            kind, word, offset = tokens[c[0]]
            if kind == "id":
                if word in env:
                    return env[word]
                if types is not None and word not in types:
                    raise ValueError(f"Unbound name {word} at offset {offset}")
                if word not in symbols:
                    symbols[word] = emit("read", "bool" if types is None else types[word], word)
                return symbols[word]
            if kind == "num":
                return emit("const", "int", int(word))
            return emit("const", "bool", word == "true")
        operator = c[0] if rule == 11 else c[1]
        _, op, offset = tokens[operator]
        args = [visit(c[-1], env)] if rule == 11 else [visit(c[0], env), visit(c[2], env)]
        kinds = [code[i][1] for i in args]
        if (op == "==" and kinds[0] != kinds[1]) or (op != "==" and set(kinds) != {"bool"}):
            raise ValueError(f"Type mismatch for {op} at offset {offset}")
        return emit(op, "bool", *args)

    check(tree, LANG.start)
    if cursor != len(tokens):
        raise ValueError("Trailing tokens")
    result = visit(tree, {})
    return dict(code=code, result=result, inputs=sorted(symbols))


def execute(ir, values):
    regs = []
    for op, kind, *args in ir["code"]:
        if op == "read":
            value = values[args[0]]
        elif op == "const":
            value = args[0]
        else:
            a = regs[args[0]]
            if op == "!":
                value = not a
            else:
                b = regs[args[1]]
                value = {"&": a and b, "|": a or b, "==": a == b, "->": not a or b}[op]
        if type(value) is not {"bool": bool, "int": int}[kind]:
            raise ValueError("Input type mismatch")
        regs.append(value)
    return regs[ir["result"]]


def compare(left, right):
    names = sorted(set(left["inputs"]+right["inputs"]))
    if len(names) > 12:
        raise ValueError("At most twelve free Boolean names")
    if any(ir["code"][ir["result"]][1] != "bool" for ir in (left, right)):
        raise ValueError("Compare Boolean expressions")
    for n, bits in enumerate(product((False, True), repeat=len(names)), 1):
        values = dict(zip(names, bits))
        a, b = execute(left, values), execute(right, values)
        if a != b:
            return dict(equivalent=False, checked=n, witness=values, left=a, right=b)
    return dict(equivalent=True, checked=2**len(names))
