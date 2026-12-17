"""Search paired-trace calculator faults and grow reproducible counterexamples."""
from itertools import product
import json
import math
import random

from . import genome, instructions, interpreter, primitive, verification

VERSION = "paired-adversary-v1"
FAULTS = primitive.FAULTS
PROBES = primitive.PROBES


def mutate(rows, fault, level, programs=None):
    if fault not in FAULTS:
        raise ValueError("Invalid trace fault")
    gene = primitive.load(fault) if programs is None else programs[fault]
    return primitive.run(gene, rows, level)


def challenge(rows, probe, strength, programs=None):
    if probe not in PROBES:
        raise ValueError("Invalid trace probe")
    gene = primitive.load(probe) if programs is None else programs[probe]
    return primitive.run(gene, rows, strength)


def fixtures(held):
    rng = random.Random(9072 if held else 9071)
    for n in ((21, 27, 35) if held else (19, 26, 31)):
        # Integers keep the differences exact even after the largest shift.
        yield [(i, i+rng.randint(-12, 12)) for i in range(n)]


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-20)


def survives(metric, reference, laws):
    for rows in [*genome.TRAIN, *genome.holdout()]:
        if not close(metric(rows), reference(rows)):
            return False
    return all(verification.passes(metric, law, verification.fixtures(True))
               for law in laws.items())


def find(reference, laws, proposal, programs):
    """Prefer the hive pairing, then search stronger mutations and probe sizes."""
    options = {}
    for fault in sorted(FAULTS, key=lambda key: key != proposal[0]):
        probes = sorted(PROBES, key=lambda key: (fault, key) != tuple(proposal))
        options[fault] = []
        for level in FAULTS[fault]:
            def mutant(rows):
                return reference(mutate(rows, fault, level, programs))

            if not survives(mutant, reference, laws):
                continue
            for probe in probes:
                for strength in PROBES[probe]:
                    cases = [challenge(rows, probe, strength, programs) for rows in fixtures(False)]
                    if all(not close(mutant(rows), reference(rows)) for rows in cases):
                        options[fault].append([level, probe, strength])
                        break
            if options[fault]:
                break
    # A loop can also expose deduplication. Retain the adjacent echo as
    # a distinct challenge even when the hive suggests reusing the loop.
    for suite in product(*options.values()):
        if {probe for _, probe, _ in suite} == set(PROBES):
            return dict(zip(options, suite, strict=True))
    raise ValueError("No complete adversary suite found")


def propose(name, ask):
    def choices(tokens):
        return "(" + " | ".join(map(json.dumps, tokens)) + ")"

    pair = ask("Choose a faulty trace calculator and an input change likely to expose it. "
               "truncate drops later rows, clip caps readings, unique removes duplicate pairs. "
               "trim removes a matching endpoint. stretch repeats every row, shift raises both columns, "
               "echo repeats only the first row in place, loop appends the first row at the end. "
               "Return a fault and probe only.", genome.TARGETS[name], 16,
               grammar='root ::= ' + choices(FAULTS) + ' " " ' + choices(PROBES)).strip().split()
    if tuple(pair) not in product(FAULTS, PROBES):
        raise ValueError("Invalid hive adversary")
    return pair


def check(name, reference, candidate, laws, ask=None):
    with interpreter.session(ask):
        return _check(name, reference, candidate, laws, ask)


def _check(name, reference, candidate, laws, ask):
    genome.path_for(name)
    folder = genome.SHELF / "adversaries"
    path = folder / (name + ".json")
    if folder.is_symlink() or path.is_symlink():
        raise ValueError("Redirected adversary shelf")
    cold = not path.exists()
    if cold:
        if not ask:
            raise ValueError(f"Missing adversary for {name}. Run methods --adversaries --grow")
        proposal = propose(name, ask)
    else:
        saved = json.loads(path.read_text(encoding="utf8"))
        proposal = saved.get("proposal") if isinstance(saved, dict) else None
        if not isinstance(proposal, list) or proposal not in map(list, product(FAULTS, PROBES)):
            raise ValueError("Invalid adversary proposal")
    _, programs = instructions.develop(ask)
    suite = find(reference, laws, proposal, programs)
    gene = dict(name=name, version=VERSION, proposal=proposal, challenges=suite)
    if not cold and saved != gene:
        raise ValueError("Altered adversary or stale evidence")
    for fault, (level, probe, strength) in suite.items():
        for base in fixtures(True):
            rows = challenge(base, probe, strength, programs)
            expected = reference(rows)
            if close(reference(mutate(rows, fault, level, programs)), expected):
                raise ValueError(f"Adversary missed {fault} on fresh rows")
            if not close(candidate(rows), expected):
                raise ValueError(f"Method {name} failed adversary {probe}")
    if cold:
        folder.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(gene, out, indent=2)
            out.write("\n")
    return gene
