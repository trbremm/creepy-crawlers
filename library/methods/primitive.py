"""Learn bounded trace programs from the previous adversary as an oracle."""
from itertools import combinations, product
import json
from pathlib import Path
import random

SHELF = Path(__file__).with_name("primitives")
VERSION = "trace-program-v1"
# Only these parameter grids are executable, including during offline replay.
FAULTS = {"truncate": (32, 64, 128, 256), "clip": (24, 32, 40, 48), "unique": (0,), "trim": (1,)}
PROBES = {"stretch": (2, 4, 8, 16), "shift": (26, 34, 42, 50), "echo": (1, 2, 4), "loop": (1, 2, 4)}


def reference(rows, name, k):
    """Frozen pre-genome behavior, used only to label and verify examples."""
    if name == "truncate":
        return rows[:k]
    if name == "clip":
        return [(min(x, 2**k), min(y, 2**k)) for x, y in rows]
    if name == "unique":
        return list(dict.fromkeys(rows))
    if name == "trim":
        return rows[:-1] if len(rows) > 1 and rows[-1] == rows[0] else rows
    if name == "stretch":
        return [r for r in rows for _ in range(k)]
    if name == "shift":
        return [(x+2**k, y+2**k) for x, y in rows]
    if name == "echo":
        return rows[:1]*k + rows
    if name == "loop":
        return rows + rows[:k]
    raise ValueError("Invalid trace probe")


GRIDS = {**FAULTS, **PROBES}
STAGES = (("replace", "prepend", "append"), ("once", "times"), ("copy", "add", "cap"))
ATOMS = ("first", "last", "prefix", "seen", "matches_first")


def selectors():
    yield ["all"]
    for size in range(1, 4):
        for terms in combinations(ATOMS, size):
            for mode in ("keep", "drop"):
                yield [mode, *terms]


def run(program, rows, k):
    from . import interpreter
    return interpreter.runner()(program, rows, k)


def teacher(program, rows, k):
    """Filter original rows, emit copies, then concatenate at most once."""
    if type(k) is not int or k not in GRIDS[program["name"]]:
        raise ValueError("Unsupported primitive strength")
    mode, *terms = program["selector"]
    join, copies, value = program["stages"]
    seen = set()
    out = []
    for i, row in enumerate(rows):
        if mode != "all":
            facts = dict(first=i == 0, last=i == len(rows)-1, prefix=i < k,
                         seen=row in seen, matches_first=row == rows[0])
            seen.add(row)
            if all(facts[t] for t in terms) != (mode == "keep"):
                continue
        if value == "add":
            row = tuple(x+2**k for x in row)
        elif value == "cap":
            row = tuple(min(x, 2**k) for x in row)
        out.extend([row] * (k if copies == "times" else 1))
    if join == "prepend":
        return out + rows
    if join == "append":
        return rows + out
    return out


def examples(name, held):
    rng = random.Random(914)
    for k in GRIDS[name]:
        if held:
            yield [], k
            yield [(1, 2)], k
            yield [(1, 2), (1, 2), (5, 6), (1, 2)], k
            for n in (2, 11, 263):
                yield [(rng.randrange(-9, 10), rng.randrange(-9, 10)) for _ in range(n)], k
            yield [(2**k-1, 2**k+1), (2**k, -2**k)], k
        else:
            a, b, c = (1, 2), (3, -4), (5, 6)
            yield [a, b, a, c, b, a], k
            yield [a, c, b, c], k
            yield [(0, 0)], k
            yield [(2**k+3, -1), (0, 2**k+7)], k
            if name == "truncate":
                yield [(i, -i) for i in range(k+2)], k


def synthesis_cases(name):
    # A short trace alone cannot distinguish an unrestricted pass from a prefix.
    yield from examples(name, False)
    for k in GRIDS[name]:
        yield [(i, 1-i) for i in range(k+1)], k


def grow(name, ask):
    from . import instructions, interpreter

    execute = interpreter.runner(ask)
    language = instructions.read()
    enabled = language["enabled"] if language else instructions.TOKENS

    def choices(stage):
        return "(" + " | ".join(map(json.dumps, stage)) + ")"

    rows, k = next(examples(name, False))
    proposal = ask("Plan a trace operation. A filter selects some original pairs. "
                   "replace uses the selected output alone, prepend puts it before the original, "
                   "append puts it after. once emits each selected row once, times emits k copies. "
                   "copy preserves values, add adds 2^k, cap limits each value to 2^k. "
                   "Return join, multiplicity and value operation separated by spaces.",
                   json.dumps(dict(operation=name, k=k, rows=rows, expected=reference(rows, name, k))),
                   20, grammar='root ::= ' + ' " " '.join(map(choices, STAGES))).strip().split()
    if tuple(proposal) not in product(*STAGES):
        raise ValueError("Invalid hive primitive proposal")
    cases = [(r, k, reference(r, name, k)) for r, k in synthesis_cases(name)]
    for stages in [proposal, *map(list, product(*STAGES))]:
        for selector in selectors():
            gene = dict(name=name, version=VERSION, proposal=proposal, stages=stages, selector=selector)
            if not set(instructions.words(gene)).issubset(enabled):
                continue
            if all(execute(gene, r, k) == expected for r, k, expected in cases):
                return gene
    raise ValueError(f"No primitive reproduced {name}")


def verify(name, gene):
    if (name not in GRIDS or not isinstance(gene, dict)
            or set(gene) != {"name", "version", "proposal", "selector", "stages"}
            or gene["name"] != name or gene["version"] != VERSION
            or gene["selector"] not in selectors()
            or any(gene[key] not in map(list, product(*STAGES)) for key in ("proposal", "stages"))):
        raise ValueError("Invalid primitive genome")
    from . import interpreter
    execute = interpreter.runner()
    for held in (False, True):
        for rows, k in examples(name, held):
            if execute(gene, rows, k) != reference(rows, name, k):
                raise ValueError(f"Primitive {name} failed replay")
    return gene


def load(name, ask=None):
    if name not in GRIDS:
        raise ValueError("Unknown trace primitive")
    path = SHELF / (name + ".json")
    if SHELF.is_symlink() or path.is_symlink():
        raise ValueError("Redirected primitive shelf")
    if path.exists():
        return verify(name, json.loads(path.read_text(encoding="utf8")))
    if not ask:
        raise ValueError(f"Missing primitive {name}. Run methods --primitives --grow")
    gene = verify(name, grow(name, ask))
    SHELF.mkdir(exist_ok=True)
    with path.open("x", encoding="utf8", newline="\n") as out:
        json.dump(gene, out, indent=2)
        out.write("\n")
    return gene


def replay(ask=None):
    from . import interpreter
    with interpreter.session(ask):
        return {name: load(name, ask) for name in GRIDS}
