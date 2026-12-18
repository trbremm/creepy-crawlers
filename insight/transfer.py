"""Recover a missing timing operation and test its reuse in a directed readout."""
from functools import partial
import json
import math

from pandora.primitive_search import learn, run, unique
from pandora.recipe_hive import Supplier, compose, execute
from . import questions, suppliers as s

SEARCH = "pandora/primitive_search.py"
HERE = "insight/transfer.py"
HEADING = "mendel/heading.py"
FILES = {questions.WORKER, questions.SOURCE, SEARCH, HERE, HEADING, "mendel/material.py", "mendel/whole.py", "mendel/rings.py",
         "genome/curious-t1.json", "genome/whole-t1.json", "docs/memory/parts.js",
         "volumes/t1_geometry.json", "volumes/field_board.py", "docs/fly/fly_field.js",
         "docs/fly/fly_parts.js"}


def calibration():
    from mendel import heading as h
    # Positive clock observations. No labels for reversed time or signed positions.
    clock = questions.clock()
    ports = questions.inventory()
    route = questions.consult(clock["survivors"], questions.library(ports))
    if route["status"] != "resolved":
        raise ValueError("Library could not distinguish the clock rules")
    # Freeze the selected parent before requesting the full historical calibration.
    parent, = route["survivors"]
    board = h.grow(1)
    xyz = board["geometry"]["xyz"]
    # Start with height. A positive displacement alone is another tie.
    rows = [([xyz[i][d], xyz[j][d], length], float(axis[d]))
            for (i,j,length),axis in zip(board["bonds"][:4], h.axes(board))
            for d in (2, 0, 1)]
    direct = learn(rows)
    joint = learn(rows, clock["survivors"])
    # Retain the prior all-parent trial as a check on the narrower search.
    selected = learn(rows, [parent])
    if unique(selected) != unique(joint):
        raise ValueError("Selected route disagrees with prior calibration")
    return dict(clock=clock, joint=joint, without_parent=direct["status"], route=route,
                selected=unique(selected))


def binary(code, ctx):
    return lambda x, y: run(code, (x, y))


def ternary(code, ctx, previous):
    return lambda x, y, length: run(code, (x, y, length), previous)


def spacings(ctx, hits, operation):
    return [operation(a, b) for a,b in zip(hits, hits[1:])]


def cloud(ctx):
    from mendel import heading
    return heading.grow(ctx["cloud"], orient=ctx.get("orientation"))


def arrows(ctx, board, operation):
    import numpy as np
    xyz = board["geometry"]["xyz"]
    return np.array([[operation(x, y, length) for x,y in zip(xyz[i],xyz[j],strict=True)]
                     for i,j,length in board["bonds"]])


def unsigned(ctx, board, operation):
    return abs(arrows(ctx, board, operation))


def trace(ctx, board, axes):
    """Iterate the memory update instead of using the closed-form evaluator."""
    from mendel.heading import DT
    import numpy as np
    body = board["body"]
    exp = body["exploration"]
    q = math.exp(-DT/exp["renewal_s"])
    motion = np.maximum(0, np.tanh(axes[:, :2] @ ctx["velocity"]/body["drive"]))
    e = np.exp(-DT*exp["habituation"]*board["material"]["plasticity"]*motion)
    state = np.zeros(len(axes))
    for _ in range(ctx["steps"]):
        state = (1-e) + q*e*state
    return [state*q**n for n in (0, *ctx["quiet"])]


def network(ctx, board, axes, traces):
    from mendel import heading as h
    kernel, _ = h.smoother(board)
    arrows = [axes[:, :2].T @ (kernel @ (1-t)) for t in traces]
    return [[h.angle(v), h.settle_part(board, v)] for v in arrows]


def operators(programs):
    # Both consumers must use the same frozen parent. Remove the old gaps port.
    code = programs["selected"]
    if code != unique(programs["joint"]) or [code["parent"]] != programs["route"]["survivors"]:
        raise ValueError("Changed primitive binding")
    return tuple(op for op in s.OPS if op.output != "gaps") + (
        Supplier("pair", SEARCH, "pair", (), partial(binary, code["parent"])),
        Supplier("scaled", SEARCH, "scaled", ("pair",), partial(ternary, code["child"])),
        Supplier("spacing", HERE, "gaps", ("hits","pair"), spacings),
        Supplier("cloud", HEADING, "cloud", (), cloud),
        Supplier("arrows", HERE, "axes", ("cloud","scaled"), arrows),
        Supplier("unsigned", HERE, "axes", ("cloud","scaled"), unsigned),
        Supplier("fade", HERE, "trace", ("cloud","axes"), trace),
        Supplier("network", HERE, "heading", ("cloud","axes","trace"), network),
    )


def context(seed, orientation=None, velocity=(.05, 0.), steps=40):
    return dict(cloud=seed, orientation=orientation, velocity=velocity,
                steps=steps, quiet=(1, 10, 30, 100, 200))


def measure(plan):
    values = execute(plan, **context(1))
    return dict(during=round(values["heading"][0][0], 7))


def reference():
    from mendel import heading as h
    return dict(during=round(h.experience_law(h.grow(1), (.05, 0.))["during"], 7))


def check(plan):
    """Two reserved clouds, opposite readings and individual edge reversals."""
    from mendel import heading as h
    import numpy as np
    cases = comparisons = 0
    for seed in (2, 3):
        n = len(h.grow(seed)["bonds"])
        first = None
        for sign in ([1]*n, [-1]*n, [1 if i%3 else -1 for i in range(n)]):
            for velocity, steps in [((.013,-.021), 17), ((-.04,.019), 53)]:
                ctx = context(seed, sign, velocity, steps)
                values = execute(plan, **ctx)
                board, axes = values["cloud"], values["axes"]
                if not np.allclose(axes, h.axes(board), rtol=0, atol=1e-12):
                    raise ValueError("Held-out directed axes changed")
                if first is None:
                    first = axes.copy()
                if not np.array_equal(axes, first*np.array(sign)[:, None]):
                    raise ValueError("A reversal changed unrelated axes")
                target = h.experience_law(board, velocity, steps, ctx["quiet"])
                expected = zip([target["during"], *target["quiet"]],
                               [target["command_during"], *target["command_quiet"]])
                for pair, answer in zip(values["heading"], expected, strict=True):
                    for got, want in zip(pair, answer, strict=True):
                        if not h.separation(got, want) <= 1e-7:
                            raise ValueError("Held-out fading heading changed")
                        comparisons += 1
                cases += 1
    return dict(clouds=[2,3], cases=cases, angles=comparisons, tolerance_degrees=1e-7)


def rebuild(base, entries):
    from . import Shelf
    from .growth import compile_plan, replay, select
    if list(compose("gaps", [op for op in s.OPS if op.output != "gaps"])):
        raise ValueError("Gap supplier still present")
    discovery = calibration()
    # Restoring from plain data takes no source, callable or answers from a study.
    ops = operators(json.loads(json.dumps(discovery)))
    recipes, roots, trials = {}, {}, {}
    for goal in ("gaps", "heading"):
        plan, result = select(goal, ops, base, entries)
        names, new = compile_plan(plan, {**base["recipes"], **recipes})
        recipes.update(new)
        saved = json.loads(json.dumps(dict(base, recipes={**base["recipes"], **recipes}), sort_keys=True))
        restored = replay(Shelf(entries, saved), goal, names[goal], ops)
        if restored != plan:
            raise ValueError("Primitive round trip changed the winner")
        result["control"] = s.verify_clock(restored) if goal == "gaps" else check(restored)
        roots[goal] = names
        trials[goal] = result
    if roots["gaps"]["pair"] != roots["heading"]["pair"]:
        raise ValueError("Lost shared primitive")
    return dict(discovery=discovery, trials=trials, roots=roots, recipes=recipes)
