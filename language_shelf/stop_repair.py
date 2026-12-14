"""Resolve ambiguous transitions with observed separating continuations."""
import json
from itertools import product

from volumes.calculus import Vertex, witness
from volumes.history import minimum
from volumes.history_repair import repair
from .clause import BASE, PAUSE, STOP, Scene
from .stop_wire import BIT, PAIRS, source

EVENTS = dict(F=(BASE + ".", "000"), G=(PAUSE, "000"), M=("The beetle follows the moth.", "000"),
              S=(STOP, "000"), H=("", "100"), A=("", "000"))


def ask(word):
    scene = Scene()
    for x in word:
        out = scene.tick(*EVENTS[x])
    return out["supported"]


def teacher():
    original = source(PAIRS[:1])

    def step(state, x):
        after, (_, support) = original.step(state, EVENTS[x])
        return after, support

    return Vertex(tuple(EVENTS), BIT, original.start, step, "teacher")


def check(play=()):
    alphabet = tuple(EVENTS)
    samples = {w: ask(w) for d in range(1, 5) for w in product(alphabet, repeat=d)}
    fit = minimum(alphabet, samples)
    patched, extra = repair(alphabet, samples, ask)
    target = teacher()
    comparisons = {}
    for candidate in (fit.first, fit.last, patched):
        diff = witness(target, candidate)
        comparisons[candidate.label] = "".join(diff) if diff else None
    for word in play:
        print(word, "support by tick")
        for v in (target, fit.first, fit.last, patched):
            print(f"{v.label:>8}", *v.run(word))
    return dict(words=len(samples), representatives=["".join(p) for p in fit.representatives],
                extra={"".join(q): y for q, y in extra.items()}, shortest=comparisons)


if __name__ == "__main__":
    import sys
    result = check(sys.argv[1:])
    if len(sys.argv) == 1:
        print(json.dumps(result, indent=2))
