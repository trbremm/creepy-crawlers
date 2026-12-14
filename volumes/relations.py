"""One-bit directed relations, read left to right. Compile the tree or its boundary."""
from collections import deque
import argparse
import json
from pathlib import Path

from . import artifacts
from .engine import require
from .genome import node

# The two entries are destinations of rail 0 and rail 1.
RAILS = {"I": (0, 1), "X": (1, 0), "Z": (0, 0), "H": (1, 1)}


def join(first, second):
    return tuple(second[i] for i in first)


def leaves(tree, depth=0):
    require(depth <= 32, "Relation nesting exceeds 32")
    if isinstance(tree, str):
        require(tree in RAILS, "Unknown relation")
        yield tree
    else:
        require(isinstance(tree, list) and len(tree) == 2, "Expected two children")
        for child in tree:
            yield from leaves(child, depth + 1)


def table(tree):
    list(leaves(tree))

    def fold(t):
        return RAILS[t] if isinstance(t, str) else join(fold(t[0]), fold(t[1]))
    return fold(tree)


def graft(tree, address, child):
    # Copy occurrences independently even if two branches share a Python list.
    def copy_at(t, path):
        if path == "":
            return copy_at(child, None)
        if path is not None:
            require(path[0] in "LR" and isinstance(t, list), "Missing child")
        if isinstance(t, str):
            return t
        return [copy_at(branch, path[1:] if path and path[0] == side else None)
                for side, branch in zip("LR", t)]

    list(leaves(tree))
    list(leaves(child))
    result = copy_at(tree, address)
    list(leaves(result))
    return result


def closure(alphabet):
    """Shortest words by endpoint behavior. Empty word is free wiring."""
    seen = {RAILS["I"]: ""}
    queue = deque(seen)
    while queue:
        start = queue.popleft()
        for letter in alphabet:
            end = join(start, RAILS[letter])
            if end not in seen:
                seen[end] = seen[start] + letter
                queue.append(end)
    return seen


def plan(tree, alphabet="XZ"):
    target = table(tree)
    best = closure(alphabet)
    if target in best:
        return {"word": best[target]}
    return {"missing_one_of": [k for k in RAILS if target in closure(alphabet + k)]}


def relation(tree):
    """Robot flag gene. Keep each join in the source. Lower to ordinary scalar ops."""
    nodes = {}
    wire = "@bit"
    for i, leaf in enumerate(leaves(tree)):
        lo, hi = RAILS[leaf]
        nodes[f"s{i}"] = node("select", wire, {"value": hi}, {"value": lo})
        wire = f"s{i}.out"
        nodes[f"b{i}"] = node("nonzero", wire)
        wire = f"b{i}.out"
    nodes["answer"] = nodes.pop(f"b{i}")
    return nodes


def descriptor(tree, fold=False):
    expected = table(tree)
    if fold:
        word = plan(tree)["word"] or "I"
        tree = list(word) if len(word) == 2 else word
    direct = fold and tree == "I"
    part = dict(inputs={"bit": "flag"}, nodes={} if direct else relation(tree),
                outputs={"answer": dict(type="flag", source="@bit" if direct else "answer.out")})
    cases = [dict(name=f"rail{i}", ticks=1, inputs={"bit": {"default": bool(i)}},
                  checks=[dict(tick=0, port="answer", equals=bool(y))])
             for i, y in enumerate(expected)]
    return dict(version=1, entry="path", modules={"path": part}, cases=cases)


def indexed(low, high, *, fixed=False):
    """Keep both inputs readable. Let b address a map applied to a."""
    modules = {}
    nodes = {}
    for label, branch in (("lo", low), ("hi", high)):
        modules[label] = descriptor(branch)["modules"]["path"]
        nodes[label] = dict(use=label, inputs={"bit": "@a"})
        nodes[label+"_rail"] = node("select", label+".answer", {"value":1}, {"value":0})
    nodes["pick"] = node("select", {"value":False} if fixed else "@b",
                         "hi_rail.out", "lo_rail.out")
    nodes["answer"] = node("nonzero", "pick.out")
    outputs = {key: dict(type="flag", source=source)
               for key,source in (("a","@a"),("b","@b"),("answer","answer.out"))}
    modules["pair"] = dict(inputs={"a":"flag","b":"flag"}, nodes=nodes, outputs=outputs)
    cases = []
    for a in (False,True):
        for b in (False,True):
            y = bool(table(high if b and not fixed else low)[a])
            cases.append(dict(name=f"row{len(cases)}", ticks=1,
                              inputs={"a":{"default":a},"b":{"default":b}},
                              checks=[dict(tick=0,port=k,equals=v)
                                      for k,v in (("a",a),("b",b),("answer",y))]))
    return dict(version=1, entry="pair", modules=modules, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tree", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fold", action="store_true", help="keep only endpoint behavior")
    args = parser.parse_args()
    tree = json.loads(args.tree.read_text(encoding="utf-8-sig"))
    compiled = artifacts.build(descriptor(tree, args.fold))
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(compiled, output, indent=2)
    print(plan(tree))
