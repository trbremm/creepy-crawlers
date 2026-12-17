"""Offline cross-branch bench. Run python -m library.methods.chomsky_trace --school PATH."""
import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from . import interpreter, primitive

RULES = json.loads(Path(__file__).with_suffix(".json").read_bytes())
HEADS = {rule[0] for rule in RULES}
JOINS = primitive.STAGES[0]


def scan(words):
    # The scanner retains words. Chomsky sees their grammatical categories.
    return ["join" if w in JOINS else w for w in words]


def decode(words, tree):
    """Check production types and leaf offsets before reading a join's payload."""
    tokens = scan(words)
    pos = 0

    def visit(symbol, node):
        nonlocal pos
        if symbol not in HEADS:
            if type(node) is not int or node != pos or pos >= len(tokens) or tokens[pos] != symbol:
                raise ValueError("Invalid trace token position")
            pos += 1
            return [words[node]]
        if (not isinstance(node, list) or not node or type(node[0]) is not int
                or not 1 <= node[0] <= len(RULES)):
            raise ValueError("Invalid trace production")
        rule = RULES[node[0]-1]
        if rule[0] != symbol or len(rule) != len(node):
            raise ValueError("Invalid trace reduction")
        return [v for child, branch in zip(rule[1:], node[1:]) for v in visit(child, branch)]

    result = visit("program", tree)
    selector, stages = result[:-3], result[-3:]
    if pos != len(words) or selector not in primitive.selectors() or tuple(stages) not in product(*primitive.STAGES):
        raise ValueError("Noncanonical trace program")
    return dict(selector=selector, stages=stages)


# A separate process avoids mixing two copies of Pandora on the same import path.
WORKER = """
import json, sys
from pandora.chomsky_school import Grammar, parse_with_pupil
rules, inputs, seeds = json.load(sys.stdin)
g = Grammar(rules)
if g.conflicts:
    raise ValueError(g.conflicts)
def compact(result):
    return result.get('tree') if result['ok'] else result['at']
formal = [compact(g.parse(seq)) for seq in inputs]
pupils = {str(s): [compact(row) for row in parse_with_pupil(g, inputs, s, custom=True)] for s in seeds}
print(json.dumps([len(g.states), len(g.tokens), formal, pupils]))
"""


def bench(school, *, on_program=None):
    if not (school / "pandora/chomsky_school.py").is_file():
        raise ValueError("Point --school at a checkout containing Pandora's Chomsky school")
    words = [s + list(t) for s, t in product(primitive.selectors(), product(*primitive.STAGES))]
    tokens = list(map(scan, words))
    incomplete = sorted({tuple(t[:-1]) for t in tokens})
    invalid = [["keep", "seen", "first", "replace", "once", "copy"],
               ["drop", "last", "last", "append", "once", "add"]]
    inputs = tokens + list(incomplete) + list(map(scan, invalid))
    seeds = [11, 29, 47]
    raw = subprocess.check_output([sys.executable, "-B", "-c", WORKER], cwd=school,
                                  input=json.dumps([RULES, inputs, seeds]).encode(), timeout=240)
    states, kinds, formal, pupils = json.loads(raw)
    if set(pupils) != set(map(str, seeds)) or len(formal) != len(inputs):
        raise ValueError("Incomplete school report")
    if any(type(x) is not int for x in formal[len(words):-len(invalid)]):
        raise ValueError("Incomplete trace accepted")
    engine = interpreter.runner()
    rows = [(0, 7), (1, 3)]
    payloads = {}
    for seed, batch in pupils.items():
        if batch != formal:
            raise ValueError(f"Pupil {seed} disagrees with formal parser")
        for w, tree in zip(words, batch[:len(words)], strict=True):
            program = decode(w, tree)
            if program["selector"] + program["stages"] != w:
                raise ValueError("Program failed round trip")
            # Echo supplies the probe strength grid only.
            values = engine(dict(name="echo", **program), rows, 2)
            original = interpreter.probe(w[:-3], w[-3:])
            if values != primitive.teacher(original, rows, 2):
                raise ValueError("Execution mismatch")
            if on_program is not None:
                on_program(seed, program)
            if w[:2] == ["keep", "first"] and len(w) == 5 and w[-2:] == ["once", "copy"]:
                payloads[w[-3]] = values
        for w, tree in zip(invalid, batch[-len(invalid):], strict=True):
            if not isinstance(tree, list):
                raise ValueError("Expected syntax success before canonical check")
            try:
                decode(w, tree)
            except ValueError as exc:
                if str(exc) != "Noncanonical trace program":
                    raise
            else:
                raise ValueError("Noncanonical trace accepted")
    if payloads.get("prepend") == payloads.get("append"):
        raise ValueError("Missing join distinction")
    return dict(states=states, token_kinds=kinds, productions=len(RULES), seeds=seeds,
                programs=len(words), syntax_forms=len(set(map(tuple, tokens))),
                incomplete=len(incomplete), noncanonical=len(invalid), witness=payloads)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--school", type=Path, default=Path("."))
    print(json.dumps(bench(parser.parse_args().school.resolve()), indent=2))
