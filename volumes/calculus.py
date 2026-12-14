"""Finite deterministic diagrams. One symbol is the whole ordered boundary at a tick."""
from collections import deque
from dataclasses import dataclass
from itertools import product
from typing import Callable

from .memory_classes import distinguish, refine


@dataclass(frozen=True)
class Vertex:
    inputs: tuple
    outputs: tuple
    start: object
    step: Callable  # (hashable state, symbol) -> (next state, output symbol)
    label: str

    def __post_init__(self):
        for port in (self.inputs, self.outputs):
            if not port or len(set(port)) != len(port):
                raise ValueError("Expected distinct symbols in a nonempty alphabet")

    def then(self, other):
        if self.outputs != other.inputs:
            raise ValueError("Ordered alphabets differ")

        def tick(state, x):
            a, y = self.step(state[0], x)
            b, z = other.step(state[1], y)
            return (a, b), z
        return Vertex(self.inputs, other.outputs, (self.start, other.start), tick,
                      f"({self.label} ; {other.label})")

    def beside(self, other):
        def tick(state, pair):
            a, y = self.step(state[0], pair[0])
            b, z = other.step(state[1], pair[1])
            return (a, b), (y, z)
        return Vertex(tuple(product(self.inputs, other.inputs)),
                      tuple(product(self.outputs, other.outputs)),
                      (self.start, other.start), tick, f"({self.label} | {other.label})")

    def close(self, external, fill, drive, take):
        """One register. drive(external, previous) supplies this tick's input."""
        if fill not in self.outputs:
            raise ValueError("Invalid initial return bundle")

        def tick(state, event):
            s, previous = state
            x = drive(event, take(previous))
            if x not in self.inputs:
                raise ValueError("Return outside input alphabet")
            s, out = self.step(s, x)
            return (s, out), out
        return Vertex(external, self.outputs, (self.start, fill), tick, f"loop({self.label})")

    def run(self, word):
        s, trace = self.start, []
        for x in word:
            if x not in self.inputs:
                raise ValueError("Unknown input")
            s, y = self.step(s, x)
            trace.append(y)
        return tuple(trace)


def pure(inputs, outputs, fn, label):
    table = {x: fn(x) for x in inputs}
    if any(v not in outputs for v in table.values()):
        raise ValueError("Output outside alphabet")
    return Vertex(inputs, outputs, (), lambda s, x: (s, table[x]), label)


def delay(symbols, fill):
    if fill not in symbols:
        raise ValueError("Invalid fill")
    return Vertex(symbols, symbols, fill, lambda s, x: (x, s), f"D[{fill}]")


def graph(v, limit=10000):
    pending, seen, edges = deque([v.start]), {v.start}, {}
    while pending:
        if len(seen) > limit:
            raise ValueError("State limit exceeded, inconclusive")
        s = pending.popleft()
        edges[s] = {}
        for x in v.inputs:
            t, y = v.step(s, x)
            if y not in v.outputs:
                raise ValueError("Invalid output")
            edges[s][x] = y, t
            if t not in seen:
                pending.append(t)
                seen.add(t)
    return edges


def witness(a, b, limit=10000):
    """Shortest separating word from reset. None proves equality for these tables."""
    if (a.inputs, a.outputs) != (b.inputs, b.outputs):
        raise ValueError("Different boundaries")
    edges = {}
    for i, v in enumerate((a, b)):
        for s, moves in graph(v, limit).items():
            edges[i, s] = {x: (y, (i, t)) for x, (y, t) in moves.items()}
    return distinguish(edges, (0, a.start), (1, b.start))


@dataclass(frozen=True)
class Fold:
    original: Vertex
    vertex: Vertex
    classes: dict

    def expand(self, history):
        """Recover the actual concrete state by replay, even for many-to-one folds."""
        s = self.original.start
        for x in history:
            if x not in self.original.inputs:
                raise ValueError("Unknown input")
            s, _ = self.original.step(s, x)
        return self.original, s


def fold(v, label, limit=10000):
    edges = graph(v, limit)
    classes = refine(edges)
    table = {}
    for s, moves in edges.items():
        for x, (y, t) in moves.items():
            table[classes[s], x] = classes[t], y
    reduced = Vertex(v.inputs, v.outputs, classes[v.start], lambda s, x: table[s, x], label)
    return Fold(v, reduced, classes)


def substitutes(target, candidates, reader=None):
    """Candidates are (cost, vertex) pairs. Return every verdict, cheapest first."""
    def view(v):
        return v if reader is None else v.then(reader)
    goal = view(target)
    return [(cost, v, witness(goal, view(v)))
            for cost, v in sorted(candidates, key=lambda pair: pair[0])]
