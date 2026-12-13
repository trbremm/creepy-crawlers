"""Compile verified scalar schedules into a pair of swappable streaming runners."""

from itertools import product

from . import artifacts as api, engine
from .engine import require
from .memory_classes import explore, refine, distinguish


class DifferentBehavior(ValueError):
    """A concrete distinguishing input sequence was found."""


def select(artifact, name):
    payload = artifact["payload"]
    require(payload["kind"] == "scalar", "Live swaps require two scalar artifacts")
    api.verify(artifact)
    for case in payload["cases"]:
        if name is None or case["name"] == name:
            return case
    raise ValueError(f"Unknown scalar case {name}")


def inputs(program, row):
    ports = program["inputs"]
    require(isinstance(row, dict) and row.keys() == ports.keys(), f"Expected inputs {list(ports)}")
    return tuple(engine.value_as(row[name], kind) for name, (_, kind) in ports.items())


def external(program, names, row):
    return [(program["inputs"][name][0], v) for name, v in zip(names, row, strict=True)]


def delays(runner):
    for _, _, args in runner.steps:
        for src, delay, fill in args:
            if delay:
                yield src, delay, fill


def observe(runner):
    """Read only prior values still visible to a delayed operand, newest first."""
    t = runner.tick
    return tuple(tuple(runner.states[(t-i) % runner.depth][src] if t >= i else fill
                       for i in range(1, delay+1)) for src, delay, fill in delays(runner))


def key(state):
    return api.encode([[engine.encoded(value) for value in q] for q in state])


def restore(program, image):
    """Rebuild the target's local ring. Unfilled edges retain their own initial values."""
    runner = engine.Runner.from_program(program)
    runner.tick = image["age"]
    for (src, delay, _), queue in zip(delays(runner), image["queues"], strict=True):
        for i in range(1, min(delay, runner.tick)+1):
            runner.states[(runner.tick-i) % runner.depth][src] = engine.decode(queue[i-1])
    return runner


def compile_plan(left, right, left_case=None, right_case=None, alphabet=None):
    cases = [select(left, left_case), select(right, right_case)]
    programs = [case["program"] for case in cases]
    names = list(programs[0]["inputs"])
    if alphabet is None:
        require(all(t == "flag" for _, t in programs[0]["inputs"].values()),
                "Scalar inputs need an explicit --alphabet JSON array")
        require(len(names) <= 6, "More than six flags need an explicit --alphabet")
        alphabet = [dict(zip(names, row)) for row in product((False, True), repeat=len(names))]
    require(isinstance(alphabet, list) and 1 <= len(alphabet) <= 64, "Expected 1 to 64 input rows")
    rows = [inputs(programs[0], row) for row in alphabet]
    require(len(set(rows)) == len(rows), "Duplicate input row")
    roots, edges, paths = explore(dict(enumerate(programs)), names, rows, limit=1024)
    classes = refine(edges)
    if classes[roots[0]] != classes[roots[1]]:
        path = distinguish(edges, roots[0], roots[1])
        witness = [alphabet[rows.index(row)] for row in path]
        a, b = roots[0], roots[1]
        for row in path:
            x, a = edges[a][row]
            y, b = edges[b][row]
        ports = list(programs[0]["outputs"])
        raise DifferentBehavior(
            f"Different at tick {len(path)-1}: {dict(zip(ports,x))} vs {dict(zip(ports,y))}. "
            f"Shortest input trace {api.encode(witness)}")

    tables = [dict(index={}, images={}) for _ in programs]
    for (side, state), label in classes.items():
        table = tables[side]
        table["index"][key(state)] = str(label)
        if str(label) not in table["images"]:
            age = min(len(paths[side, state]), programs[side]["depth"]-1)
            table["images"][str(label)] = dict(age=age, queues=[
                [engine.encoded(v) for v in q] for q in state])

    # Check every source state and input on both actual runner layouts.
    for source, moves in edges.items():
        side, state = source
        other = 1-side
        label = tables[side]["index"][key(state)]
        image = tables[other]["images"][label]
        for row, (expected, dest) in moves.items():
            original = engine.Runner.from_program(programs[side])
            for event in paths[source]:
                original.step(external(programs[side], names, event))
            require(observe(original) == state, "Source queue mismatch")
            replacement = restore(programs[other], image)
            require(classes[other, observe(replacement)] == classes[source], "Wrong restored class")
            for index, runner in ((side, original), (other, replacement)):
                actual = runner.step(external(programs[index], names, row))
                require(tuple(actual) == expected and classes[index, observe(runner)] == classes[dest],
                        "Swap changed output or successor class")
    payload = dict(kind="morph", sources=[left, right], cases=[c["name"] for c in cases],
                   alphabet=alphabet, tables=tables)
    return dict(format=api.FORMAT, version=1, payload=payload, sha256=api.digest(payload))


def summary(payload):
    left, right = payload["tables"]
    sizes = [len(t["index"]) for t in (left, right)]
    n = len(payload["alphabet"])
    return (f"Equivalent for {n} allowed input rows | {sizes[0]} + {sizes[1]} states | "
            f"{len(left['images'])} shared classes | {sum(sizes)*n} swap transitions checked")


def verify_plan(payload):
    left, right = payload["sources"]
    a, b = payload["cases"]
    rebuilt = compile_plan(left, right, a, b, payload["alphabet"])
    require(api.digest(payload) == rebuilt["sha256"], "Swap plan differs from recompilation")
    return summary(payload)


class LivePair:
    """Use a verified plan. Only the active physical runner advances."""

    def __init__(self, payload):
        self.programs = [next(c["program"] for c in src["payload"]["cases"] if c["name"] == name)
                         for src, name in zip(payload["sources"], payload["cases"], strict=True)]
        self.names = list(self.programs[0]["inputs"])
        self.allowed = {inputs(self.programs[0], row) for row in payload["alphabet"]}
        self.tables = payload["tables"]
        self.reset()

    def reset(self):
        self.side = self.tick = 0
        self.runner = engine.Runner.from_program(self.programs[0])

    def swap(self):
        label = self.tables[self.side]["index"][key(observe(self.runner))]
        other = 1-self.side
        self.runner = restore(self.programs[other], self.tables[other]["images"][label])
        self.side = other

    def step(self, row):
        values = inputs(self.programs[0], row)
        require(values in self.allowed, f"Tick {self.tick}: input outside verified alphabet")
        program = self.programs[self.side]
        result = self.runner.step(external(program, self.names, values))
        self.tick += 1
        return dict(zip(program["outputs"], result, strict=True))


def stream(payload, rows):
    pair = LivePair(payload)
    for row in rows:
        if row is None:
            pair.reset()
        elif row == "swap":
            pair.swap()
        else:
            yield pair.step(row)
