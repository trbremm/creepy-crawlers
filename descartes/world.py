"""The environment owns all physical wiring. Neither side gets a name in training."""
from fractions import Fraction
import json
from pathlib import Path
import numpy as np
from volumes.engine import Compiler, Runner
from volumes.memory_classes import explore

HERE = Path(__file__).resolve().parent
SYMBOLS = "HWRB"
SPEC = HERE.parent / "volumes/examples/latch.json"
PROGRAM = Compiler(json.loads(SPEC.read_text())).build(prune_dead=True)
PORTS = ("write", "reset", "extra")
ROWS = [(Fraction(c in "WB"), c in "RB", Fraction(0)) for c in SYMBOLS]


def compile_world():
    # Batch the actual reachable graph. Check every edge on the streaming runner.
    roots, edges, paths = explore({"board": PROGRAM}, PORTS, ROWS)
    states = {k: i for i, k in enumerate(edges)}
    table = np.empty((len(states), 4, 2), dtype=int)
    slots = [PROGRAM["inputs"][p][0] for p in PORTS]
    for k, moves in edges.items():
        for i, row in enumerate(ROWS):
            out, dest = moves[row]
            runner = Runner.from_program(PROGRAM)
            for event in paths[k] + (row,):
                actual = runner.step(zip(slots, event))
            assert tuple(actual) == out
            table[states[k], i] = states[dest], out[0]
    return states[roots["board"]], table


START, TABLE = compile_world()


def run(commands):
    state = np.full(len(commands), START)
    screen = np.empty_like(commands)
    for t, action in enumerate(commands.T):
        state, screen[:, t] = TABLE[state, action].T
    return screen


def experience(seed):
    rng = np.random.default_rng(seed)
    actions, other = rng.integers(4, size=(2, 8192, 8))
    swap = rng.integers(2, size=(8192, 1)).astype(bool)
    x, y = run(actions), run(other)
    return actions, np.where(swap, y, x), np.where(swap, x, y)
