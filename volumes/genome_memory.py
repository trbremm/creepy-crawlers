"""Discover memory shared by folded clocks. Run python -S -m volumes.genome_memory."""

from itertools import combinations, product

from . import engine, genome
from .memory_classes import distinguish, explore, refine


def clocks():
    gene = genome.gene("Flash every 8 ticks")
    _, winner, _ = genome.develop(gene)
    short, _ = genome.fold(tuple((i, 0) for i in range(4)), gene)
    long, _ = genome.fold(tuple((i, 0) for i in range(8)), gene)
    assert winner["modules"] == genome.descriptor(short, -1)["modules"]
    return dict(plain=genome.descriptor(long, 1), signed=winner,
                toggle=genome.descriptor(short, 1, toggle=True))


def replay(program, names, path):
    run = engine.Runner.from_program(program)
    slots = [program["inputs"][name][0] for name in names]
    return [tuple(run.step(zip(slots, row))) for row in path]


def audit(specs, names, alphabet):
    programs = {k: engine.Compiler(d).build(prune_dead=True) for k, d in specs.items()}
    roots, edges, paths = explore(programs, names, alphabet)
    classes = refine(edges)
    for key, moves in edges.items():
        for row, (out, dest) in moves.items():
            assert replay(programs[key[0]], names, paths[key] + (row,))[-1] == out
    for a, b in combinations(edges, 2):
        assert (classes[a] == classes[b]) == (distinguish(edges, a, b) is None)
    print(len(edges), "states,", len(edges)*len(alphabet), "edges,", len(set(classes.values())), "classes")
    for label in programs:
        ids = [classes[k] for k in edges if k[0] == label]
        print(label, "classes in discovery order", ids)
    return programs, roots, edges, classes


def follow(edges, state, path):
    for row in path:
        state = edges[state][row][1]
    return state


def main():
    specs = clocks()
    print("Closed")
    _, roots, _, classes = audit(specs, ("open",), [(False,)])
    assert len({classes[r] for r in roots.values()}) == 1
    print("Open or closed")
    programs, roots, edges, classes = audit(specs, ("open",), [(False,), (True,)])
    for a, b in combinations(roots, 2):
        path = distinguish(edges, roots[a], roots[b])
        print(a, b, "equivalent" if path is None else "shortest opening ticks " +
              str([i for i, (opened,) in enumerate(path) if opened]) + f", differs at {len(path)-1}")
        assert (path is None) == (a == "signed" and b == "toggle")
    for t in (3, 7):
        path = tuple((i == t,) for i in range(9))
        print("open at", t, {k: "".join(x for x, in replay(p, ("open",), path))
                             for k, p in programs.items()})
    dead = [follow(edges, roots["toggle"], [(i == t,) for i in range(8)]) for t in (3, 7)]
    assert dead[0] != dead[1] and classes[dead[0]] == classes[dead[1]]
    print("Merged toggle queues", [tuple(int(q[0]) for q in key[1]) for key in dead])

    # Separate intervention. Replace the head sample with +1, preserving all other state.
    print("Toggle with optional injection")
    board = specs["toggle"]["modules"]["ring"]
    board["inputs"]["inject"] = "flag"
    head = board["nodes"]["c0"]
    board["nodes"]["c0"] = genome.node("select", "@inject", {"value": 1}, head["inputs"][0])
    names = ("open", "inject")
    programs, roots, edges, classes = audit({"toggle": specs["toggle"]}, names,
                                           list(product((False, True), repeat=2)))
    histories = [tuple((i == t, False) for i in range(8)) for t in (3, 7)]
    pair = [follow(edges, roots["toggle"], h) for h in histories]
    witness = distinguish(edges, *pair)
    assert witness == ((False, True),)
    print("Inject at 8 after cuts at 3 and 7", [replay(programs["toggle"], names, h+witness)[-1][0]
                                               for h in histories])


if __name__ == "__main__":
    main()
