"""Bounded development. No oracle, held-out histories or policy labels here."""
from itertools import product, permutations, combinations
from pathlib import Path
from collections import defaultdict
import json
import random

from basis.language import compile_bit, grammar, network, rows, run, search
from cambrian.inquiry import Scientist

HERE = Path(__file__).parent
ROOT = HERE.parent
LIB = json.loads((ROOT / "basis/extended.json").read_text())
BASE = {"pick": LIB["pick"]}
BITS = tuple(rows(2))
PINS = ("ab", "cd", "ac")


def mask(table):
    return int(table[::-1], 2)


def table(program, n):
    return "".join(map(str, run(program, rows(n))))


def extract(observations, names, bound=3, basis=BASE):
    """External enumerator. Keep a shortest genotype and measured expansion."""
    if len(names) not in (2, 3) or not 1 <= bound <= 4 or len(basis) > 3:
        raise ValueError("outside experiment")
    if len(observations) != 2**len(names) or set(observations) - set("01"):
        raise ValueError("incomplete observations")
    goal = mask(observations)
    found, tries = search(basis, names, bound, [goal])
    rec = dict(inputs=names, observed=observations, attempts=tries, distinct=len(found))
    if goal in found:
        cost, tree, ordinal = found[goal]
        p = compile_bit(tree, names, basis)
        if table(p, len(names)) != observations:
            raise ValueError("lowering mismatch")
        rec.update(tree=tree, calls=cost, ordinal=ordinal, steps=len(p["steps"]))
    return rec


def infer(log, width):
    """Exactly consistent outcomes only. Ambiguity is evidence against a port."""
    outcomes = defaultdict(set)
    for x, success in log:
        outcomes[tuple(x)].add(int(success))
    if any(len(outcomes[x]) != 1 for x in rows(width)):
        raise ValueError("missing or contradictory outcomes")
    return "".join(str(next(iter(outcomes[x]))) for x in rows(width))


def collect(ports):
    shelf, lineage, records = {}, {}, []
    for name, arity, observe in ports:
        bits = "".join(str(int(observe(*x))) for x in rows(arity))
        rec = extract(bits, "abc"[:arity])
        records.append(dict(port=name, **rec))
        if "tree" in rec:
            word = next((k for k in shelf if shelf[k] == bits), name)
            shelf[word] = bits
            lineage.setdefault(word, []).append(name)
    return dict(gates=shelf, ancestry=lineage, attempts=records, language=grammar(shelf))


def propose(part, consumer, pin):
    """One typed connection in this single-clock, one-bit fragment."""
    gates = grammar({"p": part, "q": consumer})["gates"]
    a, b = (len(gates[k]["inputs"]) for k in "pq")
    if type(pin) != int or not 0 <= pin < b:
        raise ValueError("missing pin")
    args = list("xyz"[:b])
    args[pin] = ["p", *"abc"[:a]]
    return ["q", *args]


def choose(columns, live, available, gates):
    # Host supplies order, candidate simulations and fallback. Gate decides eligibility.
    if len(live) in gates:
        for i in available:
            if gates[len(live)][tuple(columns[i][j] for j in live)]:
                return i
    return available[0]


def trial(columns, reply, gates, forced=(), teacher=False):
    """Only reply(i) can observe the subject. Equal probe cap, abstain on ties."""
    mind = Scientist(tuple(range(len(columns[0]))))
    available = list(range(len(columns)))
    log = []
    for k in range(1 if len(mind.live) == 2 else 2):
        if len(mind.live) < 2:
            break
        if k < len(forced):
            i = forced[k]
        elif teacher:
            i = mind.choose({i: columns[i] for i in available}, dict.fromkeys(available, 1))
            if i is None:
                break
        else:
            i = choose(columns, mind.live, available, gates)
        available.remove(i)
        y = reply(i)
        log.append((i, y, mind.observe(columns[i], y)))
    return log


def compiled(rec):
    names = rec["inputs"]
    p = compile_bit(rec["tree"], names, BASE)
    return dict(zip(rows(len(names)), run(p, rows(len(names)))))


def scores(genome):
    """Memoize the entire native phenotype. No truth label read at deployment."""
    p = network(genome["cells"], "abcd", genome["basis"])
    from volumes.memory_classes import transition
    state, step, _ = transition(p, "abcd")
    output = list(p["outputs"]).index("ask")
    return {x:int(step(state, x)[1][output]) for x in rows(4)}, len(p["steps"])


def assemble(pair, rule, pins=PINS):
    # Both macros expand to *derived* trees over pick.
    def bind(t, env):
        if isinstance(t, list):
            return [t[0], *(bind(c, env) for c in t[1:])]
        return env.get(t, t)
    cells = {key:bind(pair["tree"], dict(zip("ab", pin)))
             for key, pin in zip("uvw", pins)}
    cells["ask"] = rule["tree"]
    return dict(cells=cells, basis=BASE)


def learn(shelf, seed):
    rng = random.Random(seed)
    tasks = [tuple(map(int, bits)) for bits in shelf["gates"].values() if len(bits) == 4]
    rng.shuffle(tasks)
    pairs, groups = [], []
    for rivals in permutations(tasks, 2):
        for i, x in enumerate(zip(*rivals)):
            survivors = [Scientist((0, 1)).observe(x, y) for y in x]
            pairs.append((rivals, i, x, survivors, all(len(s) == 1 for s in survivors)))
    pair = extract(infer([(r[2], r[-1]) for r in pairs], 2), "ab")
    gate = compiled(pair)
    for rivals in combinations(tasks, 4):
        columns = list(zip(*rivals))
        for i, (a, b, c, d) in enumerate(columns):
            features = (gate[a,b], gate[c,d], gate[a,c])
            trails = [trial(columns, target.__getitem__, {2:gate}, [i]) for target in rivals]
            success = all(len(path[-1][-1]) == 1 for path in trails)
            groups.append((rivals, i, features, trails, success))
    rule = extract(infer([(r[2], r[-1]) for r in groups], 3), "uvw", 4)
    if "tree" not in rule:
        raise ValueError("outside search budget")
    return dict(pair=pair, rule=rule, genome=assemble(pair, rule)), dict(pairs=pairs, groups=groups)


def observe_gate(records):
    """Isolated copier receives only three simultaneous bits and one action."""
    return extract(infer(records, 3), "uvw", 4)
