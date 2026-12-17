"""Grow metamorphic checks for paired metrics. Never run instructions from text."""
from itertools import product
import json
import math
import random
import struct

from . import genome

VERSION = "paired-laws-v1"
# Dyadic inputs keep small differences exactly representable after translation.
SHIFTS = {
    "swap": lambda rows: [(y, x) for x, y in rows],
    "double": lambda rows: [(2*x, 2*y) for x, y in rows],
    "offset": lambda rows: [(x, y+3) for x, y in rows],
    "translate": lambda rows: [(x+2**35, y+2**35) for x, y in rows],
    "repeat": lambda rows: [r for r in rows for _ in range(2)],
    "reverse": lambda rows: rows[::-1],
}
EFFECTS = {
    "same": lambda v: v,
    "negate": lambda v: -v,
    "twice": lambda v: 2*v,
    "plus3": lambda v: v+3,
}


def fixtures(held):
    rng = random.Random(9017 if held else 9016)
    for n in ((25, 29, 37) if held else (23, 28, 33)):
        yield [(rng.randint(-64, 64)/8, rng.randint(-64, 64)/8) for _ in range(n)]


def passes(metric, law, cases):
    shift, effect = law
    return all(math.isclose(metric(SHIFTS[shift](rows)), EFFECTS[effect](metric(rows)),
                            rel_tol=1e-12, abs_tol=1e-12) for rows in cases)


def discover(reference, proposal):
    """Use the first supported relation per intervention, omitting unsupported ones."""
    laws = {}
    for shift, effect in [proposal, *product(SHIFTS, EFFECTS)]:
        if shift not in laws and passes(reference, (shift, effect), fixtures(False)):
            laws[shift] = effect
    return laws


def controls(metric, held):
    def narrow(x):
        return struct.unpack("f", struct.pack("f", x))[0] if abs(x) >= 2**30 else x

    if held:
        return {"tail_only": lambda rows: metric(rows[-43:]),
                "saturate": lambda rows: metric([(min(x, 2**31), min(y, 2**31)) for x, y in rows])}
    return {"head_only": lambda rows: metric(rows[:41]),
            "narrow": lambda rows: metric([(narrow(x), narrow(y)) for x, y in rows])}


def audit(name, gene, reference):
    if (not isinstance(gene, dict) or set(gene) != {"version", "name", "proposal", "revision", "laws"}
            or gene["version"] != VERSION or gene["name"] != name):
        raise ValueError("Invalid verifier identity")
    proposal = gene["proposal"]
    if not isinstance(proposal, list) or proposal not in map(list, product(SHIFTS, EFFECTS)):
        raise ValueError("Invalid verifier proposal")
    revision = gene["revision"]
    if not isinstance(revision, str) or revision not in EFFECTS:
        raise ValueError("Invalid verifier revision")
    laws = gene["laws"]
    if not laws or laws != discover(reference, (proposal[0], revision)):
        raise ValueError("Incomplete or altered verifier laws")
    for law in laws.items():
        if not passes(reference, law, fixtures(True)):
            raise ValueError(f"Reference rejected verifier law {law}")
    for held in (False, True):
        for fault, mutant in controls(reference, held).items():
            if all(passes(mutant, law, fixtures(held)) for law in laws.items()):
                raise ValueError(f"Verifier missed control {fault}")


def grow(name, ask, reference):
    def choices(tokens):
        return "(" + " | ".join(map(json.dumps, tokens)) + ")"

    proposal = ask("Propose a test of a metric on expected, observed pairs. "
                   "swap exchanges columns, double multiplies both by 2, offset adds 3 to observed, "
                   "translate adds the same constant to both, repeat duplicates each pair, "
                   "reverse reverses time. Predict the metric effect: same, negate, twice or plus3. "
                   "Return the input change and effect only.",
                   genome.TARGETS[name], 16,
                   grammar='root ::= ' + choices(SHIFTS) + ' " " ' + choices(EFFECTS)).strip().split()
    if tuple(proposal) not in product(SHIFTS, EFFECTS):
        raise ValueError("Invalid hive law")
    shift, revision = proposal
    if not passes(reference, proposal, fixtures(False)):
        evidence = [[reference(rows), reference(SHIFTS[shift](rows))] for rows in fixtures(False)]
        revision = ask("Your prediction failed. Each row gives the metric before and after the change. "
                       "Which relation fits? same means equal, negate flips sign, twice doubles, "
                       "plus3 adds three. Reply with the relation only.",
                       json.dumps(dict(change=shift, failed=revision, measurements=evidence)),
                       12, grammar="root ::= " + choices(EFFECTS)).strip()
        if revision not in EFFECTS:
            raise ValueError("Invalid hive revision")
    return dict(name=name, version=VERSION, proposal=proposal, revision=revision,
                laws=discover(reference, (shift, revision)))


def check(name, recipe, ask=None, *, adversaries=False):
    """Calibrate against trusted math before testing the candidate interpreter."""
    genome.path_for(name)
    folder = genome.SHELF / "verification"
    path = folder / (name + ".json")
    if folder.is_symlink() or path.is_symlink():
        raise ValueError("Redirected verification shelf")

    def reference(rows):
        return genome.reference(name, rows)

    def candidate(rows):
        return genome.run(recipe, rows)

    cold = not path.exists()
    if cold and not ask:
        raise ValueError(f"Missing verifier for {name}. Run methods --verify --grow")
    gene = grow(name, ask, reference) if cold else json.loads(path.read_text(encoding="utf8"))
    audit(name, gene, reference)
    for law in gene["laws"].items():
        if not passes(candidate, law, fixtures(True)):
            raise ValueError(f"Method {name} failed verifier law {law}")
    from . import adversary
    attacks = adversary.check(name, reference, candidate, gene["laws"], ask)
    if cold:
        folder.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(gene, out, indent=2)
            out.write("\n")
    return attacks if adversaries else gene
