"""One bit per port. Lower arbitrary finite gates to exact volume boards."""
from itertools import product
from math import log2
from volumes import engine
from volumes.genome import node


def rows(n):
    return product((0, 1), repeat=n)


def grammar(shelf):
    ports = {}
    for name, table in shelf.items():
        engine.name(name)
        if not isinstance(table, str) or not 2 <= len(table) <= 8 or len(table) & (len(table)-1) or set(table)-set("01"):
            raise ValueError(f"{name}: expected 2, 4 or 8 binary outcomes")
        ports[name] = dict(inputs=["bit"] * int(log2(len(table))), output="bit", table=table)
    return dict(gates=ports, leaves=[0, 1, "input name", "old"],
                old="previous output, initially zero", network="ordered cells, ~name reads preceding tick of any cell, initially zero", call="[name, *ordered children]")


def read(tree, env, shelf):
    if type(tree) is int and tree in (0, 1):
        return tree
    if isinstance(tree, str):
        return env[tree]
    op, *args = tree
    index = 0
    for child in args:
        index = 2*index + read(child, env, shelf)
    return int(shelf[op][index])


def compile_bit(tree, names, shelf):
    return network({"bit": tree}, names, shelf)


def network(trees, names, shelf):
    """Named cells. Local old is the only backward edge."""
    gates = grammar(shelf)["gates"]
    inputs = {engine.name(k): "scalar" for k in names}
    if "old" in inputs or len(inputs) != len(names):
        raise ValueError("duplicate or reserved port")
    if set(inputs) & trees.keys() or "old" in trees:
        raise ValueError("ambiguous binding")
    nodes, wires = {}, {}

    def put(op, *args):
        key = f"g{len(nodes)}"
        nodes[key] = node(op, *args)
        return key + ".out"

    def lower(t):
        if type(t) is int and t in (0, 1):
            return {"value": t}
        if isinstance(t, str) and t.startswith("~") and t[1:] in trees:
            return dict(delay=1, initial=0, **{"from": "out_"+t[1:]+".out"})
        if t == "old":
            return dict(delay=1, initial=0, **{"from": dest+".out"})
        if isinstance(t, str) and t in wires:
            return wires[t]
        if isinstance(t, str) and t in inputs:
            return "@"+t
        if not isinstance(t, list) or not t or not isinstance(t[0], str) or t[0] not in gates:
            raise ValueError(f"unbound port or unavailable gate: {t}")
        gate = gates[t[0]]
        if len(t)-1 != len(gate["inputs"]):
            raise ValueError(f"{t[0]} requires {len(gate['inputs'])} bits")
        flags = [put("nonzero", lower(child)) for child in t[1:]]

        def split(bits, i=0):
            if len(set(bits)) == 1:
                return {"value": int(bits[0])}
            mid = len(bits)//2
            return put("select", flags[i], split(bits[mid:], i+1), split(bits[:mid], i+1))
        return split(gate["table"])

    for key, tree in trees.items():
        dest = "out_" + engine.name(key)
        nodes[dest] = node("add", lower(tree), {"value": 0})
        wires[key] = dest+".out"
    board = dict(inputs=inputs, nodes=nodes, outputs={key: dict(type="scalar", source=value) for key,value in wires.items()})
    return engine.Compiler(dict(version=1, entry="cell", modules={"cell": board}, cases=[])).build(prune_dead=True)


def run(program, samples):
    runner = engine.Runner.from_program(program)
    for row in samples:
        if len(row) != len(program["inputs"]) or any(type(x) is not int or x not in (0, 1) for x in row):
            raise ValueError("expected one bit per input")
        yield int(runner.step([(slot, engine.value_as(v, typ))
                               for (slot, typ), v in zip(program["inputs"].values(), row)])[0])


def search(shelf, names, bound, targets=(), *, literals=(0,1)):
    """Least tree cost per truth vector. All child costs strictly smaller."""
    gates = grammar(shelf)["gates"]
    samples = list(rows(len(names)))
    layers = [[] for _ in range(bound+1)]
    found = {}
    tries = 0

    def keep(mask, cost, tree):
        if mask not in found:
            found[mask] = cost, tree, tries
            layers[cost].append(mask)

    full = (1 << len(samples))-1
    for bit in literals:
        if type(bit) is not int or bit not in (0,1):
            raise ValueError('literal must be a bit')
        keep(full*bit, 0, bit)
    for i, name in enumerate(names):
        keep(sum(row[i]<<j for j, row in enumerate(samples)), 0, name)

    def partition(total, n):
        if n == 1:
            yield (total,)
        else:
            for i in range(total+1):
                for rest in partition(total-i, n-1):
                    yield (i, *rest)

    for cost in range(1, bound+1):
        for op, gate in gates.items():
            n = len(gate["inputs"])
            ones = [r for r, b in zip(rows(n), shelf[op]) if b == "1"]
            for sizes in partition(cost-1, n):
                for args in product(*(layers[i] for i in sizes)):
                    tries += 1
                    mask = 0
                    for row in ones:
                        term = full
                        for bit, x in zip(row, args):
                            term &= x if bit else ~x
                        mask |= term
                    keep(mask, cost, [op, *(found[x][1] for x in args)])
        if len(found) == full+1 or targets and set(targets) <= found.keys():
            break
    return found, tries
