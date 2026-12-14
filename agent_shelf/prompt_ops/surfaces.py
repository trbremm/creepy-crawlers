"""Prompt surfaces. A scene is an ordered tuple of (identifier, bit)."""
from itertools import permutations, product

NAMES = ["A B C", "red blue green", "claim trace noise"]
CUBE = list(product(range(2), repeat=3))


def cases(group):
    for bits in CUBE:
        for order in permutations(zip(group.split(), bits)):
            yield bits, order


def facts(scene):
    return "".join(f">>> {k} = {v}\n" for k, v in scene)


def ask(scene, expr):
    return facts(scene) + f">>> print({expr})\n"


def wire(u, v):
    return ask([("A", u), ("B", v)], "A ^ B")


def prompts():
    for u, v in product(range(2), repeat=2):
        yield wire(u, v)
        yield ask([], f"{u} ^ {v}")
    for group in NAMES:
        a, b, c = group.split()
        for _, s in cases(group):
            yield facts(s)
            for expr in (a, b, c, "0", f"{a} ^ {b}", f"{b} ^ {a}", f"int({a} != {b})",
                         f"{a} ^ {c}", f"{a} ^ {a}", f"{a} ^ {a} ^ {b}",
                         f"{a} ^ ({a} ^ {b})", f"({a} ^ {a}) ^ {b}"):
                yield ask(s, expr)
            for x, y in ((a, b), (b, a)):
                yield facts(s) + f">>> {x}\n"
                yield ask(s, f"({x})")
                for u in range(2):
                    yield ask(s, x) + f"{u}\n" + ask([], y)
                    yield ask(s, x) + f"{u}\n" + ask([], x)


if __name__ == "__main__":
    from pathlib import Path
    import sys, time
    from agent_shelf.information.single import infer
    start = time.monotonic()
    rows = infer(list(dict.fromkeys(prompts())), Path(sys.argv[1]))
    print(len(rows), sum(r["length"] for r in rows), time.monotonic()-start)
