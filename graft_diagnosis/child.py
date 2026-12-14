"""Run python -B -m graft_diagnosis.child. A third answer for the hidden-seed observer."""
from itertools import product
import json
import subprocess
import sys
from .replay import GRID, MENU, SEEDS, HERE, subject, question, g
from scavenger.grow import BASE, network
from volumes.memory_classes import transition


def index(words):
    return sum(g.NAMES.index(word) << (3*i) for i, word in enumerate(reversed(words)))


def grow(codes):
    output = subprocess.run(["node", str(HERE / "develop.mjs")], check=True,
                            input=json.dumps(codes), text=True, capture_output=True)
    return dict(cells=json.loads(output.stdout), inputs=[f"p{i}" for i in range(9)], basis=BASE)


def reader(gene):
    program = network(gene["cells"], gene["inputs"], gene["basis"])
    start, step, _ = transition(program, gene["inputs"])
    assert not start

    def read(i):
        _, bits = step(start, tuple(map(int, f"{i:09b}")))
        return sum(int(b) << k for k, b in enumerate(bits))

    return read, len(program["steps"])


def main():
    worlds = [subject(seed) for seed in SEEDS]
    nominal = [(code, ask(GRID, shift)) for ask in worlds
               for code, shift in enumerate(MENU.values(), 1)]
    singles = [(n, 0) for n in range(2, 8)] + [(0, n) for n in range(2, 8)]
    tests = [ask(GRID, shift) for ask in worlds for shift in singles]
    first = (437, 4)

    def transcript(row, probes):
        return tuple(row[i] for i in probes)

    def accepted(probes):
        bank = {transcript(row, probes) for _, row in nominal}
        return sum(transcript(row, probes) in bank for row in tests)

    assert accepted(first) == 8
    solutions = [i for i in range(len(GRID)) if not accepted((*first, i))]
    print("third choices", len(solutions), solutions[:4], flush=True)
    assert len(solutions) == 179 and solutions[0] == 1
    probes = (*first, solutions[0])
    codes = [0]*512
    for code, row in nominal:
        slot = index(transcript(row, probes))
        assert codes[slot] in (0, code)
        codes[slot] = code
    gene = grow(codes)
    path = HERE / "child.json"
    if '--save' in sys.argv:
        path.write_text(json.dumps(gene, separators=(",", ":"))+"\n")
    frozen = json.loads(path.read_text())
    assert gene == frozen
    read, steps = reader(frozen)
    assert list(map(read, range(512))) == codes
    print(probes, question(probes[-1]), "steps", steps)
    crossed = (probes[1], probes[0], probes[2])
    correct = sum(read(index(transcript(r, crossed))) == c for c, r in nominal)
    assert correct == 2
    print("crossed correct", correct)
    assert all(not read(index(transcript(r, probes))) for r in tests)
    aliases = []
    for seed, ask in zip(SEEDS, worlds):
        for code, shift in enumerate(MENU.values(), 1):
            assert read(index(ask(GRID[list(probes)], shift))) == code
        for shift in product(range(1, 8), repeat=2):
            if shift == (1, 1):
                continue
            words = ask(GRID[list(probes)], shift)
            verdict = read(index(words))
            if verdict:
                aliases.append((seed, shift, words, verdict))
    assert [(s, d, v) for s, d, _, v in aliases] == [
        (11, (6, 3), 1), (29, (7, 2), 1), (29, (7, 3), 3)]
    print("double aliases", len(aliases), "of 144", aliases[:4])


if __name__ == "__main__":
    main()
