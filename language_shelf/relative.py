"""Which address survives a relative stop? Compare whole compiled transition graphs."""
import json
from functools import lru_cache
from itertools import product

from volumes import engine
from volumes.calculus import Vertex, fold, graph, witness
from volumes.memory_classes import transition, distinguish
from .episode_check import MODELS, refer
from .episodes import build, inputs

CUES = {"absolute": ("first", "second"), "relative": ("it", "other"),
        "mixed": ("it", "other", "earlier")}
BIT = (0, 1)


def model(same, tied, swap, seed, mode, two_targets=False, visible=False):
    program = build(2)
    names = tuple(program["inputs"])
    start, tick, _ = transition(program, names)
    earlier = int(swap)
    actors = (0, 0 if same else 2)

    @lru_cache(None)
    def row(op, lane, text, hunger):
        data = inputs(op, lane, text, hunger)
        return tuple(engine.value_as(data[k], program["inputs"][k][1]) for k in names)

    def advance(state, op, lane, hunger, text=""):
        after, y = tick(state, row(op, lane, text, hunger))
        return after, dict(zip(program["outputs"], map(int, y)))

    first, _ = advance(start, "new", earlier, "000", "The beetle follows the light.")
    second = "The beetle follows the light." if same else "The moth follows the light."
    if two_targets:
        if not same:
            raise ValueError("Both targets use the beetle")
        second = "The beetle follows the moth."
    initial, out = advance(first, "new", 1-earlier, "111", second)
    cues = CUES[mode]
    hunger = ("000", "101") if tied else ("000", "001", "100", "101")
    commands = [("", ""), *product(("stop", "resume"), cues)]
    alphabet = tuple((op, cue, h) for op, cue in commands for h in hunger)

    @lru_cache(None)
    def resolve(focus, cue):
        if mode == "absolute":
            return earlier ^ int(cue == "second")
        return refer({"focus": focus}, cue, (0, 1), earlier, seed)

    @lru_cache(None)
    def compiled(state, event):
        queues, focus = state
        op, cue, h = event
        lane = resolve(focus, cue) if op else 0
        after, r = advance(queues, op, lane, h)
        answer = sum(r[f"b{i}_active"] * (r[f"b{i}_target"] if visible else 1)
                     for i in range(2))
        return (after, r["focus"]), answer

    def manual(state, event):
        # Logical birth order only, no physical lane or access to the compiler.
        focus, connected = state
        op, cue, h = event
        requested = {"first": 0, "earlier": 0, "second": 1, "it": focus,
                     "other": 1-focus, "": None}[cue]
        if op == "resume":
            focus, connected = requested, True
        if op == "stop" and requested == focus:
            connected = False
        value = 1+focus if two_targets and visible else 1
        return (focus, connected), value if connected and h[actors[focus]] == "0" else 0

    outputs = (0, 1, 2) if visible else BIT
    return (Vertex(alphabet, outputs, (initial, out["focus"]), compiled, "episodes"),
            Vertex(alphabet, outputs, (1, True), manual, "route"))


def audit(same, tied, swap, seed, mode):
    target, manual = model(same, tied, swap, seed, mode)
    reduced = fold(target, "minimal").vertex
    diff = witness(manual, reduced)
    if diff is not None:
        raise AssertionError((seed, swap, diff))
    edges = graph(manual)
    tails = [distinguish(edges, (0, enabled), (1, enabled)) for enabled in (True, False)]
    return dict(reachable=len(graph(target)), states=len(graph(reduced)),
                active_split=tails[0], stopped_split=tails[1])


def experiment():
    report = {}
    for same, tied, mode in product((True, False), (True, False), CUES):
        key = "/".join(("same" if same else "distinct", "tied" if tied else "independent", mode))
        for seed, swap in product(MODELS, (False, True)):
            row = audit(same, tied, swap, seed, mode)
            if report.setdefault(key, row) != row:
                raise AssertionError((key, seed, swap))
    return report


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
