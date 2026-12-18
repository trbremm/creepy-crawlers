"""Trusted numerical primitives and independent controls for local recipe search."""
from functools import lru_cache
import json

from pandora.recipe_hive import ROOT, Supplier, execute, worker


def fold(ctx, grid):
    from volumes.genome import fold
    shape, _ = fold(grid, dict(turns=[1, -1], hinges=2))
    return shape


def plain(ctx, shape):
    from volumes.genome import descriptor
    return descriptor(shape, 1)


def switch(ctx, shape):
    from autobrain.dna.parity import lag_descriptor
    return lag_descriptor(shape) if ctx["slow"] else plain(ctx, shape)


def pulse(ctx, circuit):
    from volumes.engine import Compiler, Runner
    program = Compiler(circuit).build({}, prune_dead=True)
    runner = Runner.from_program(program)
    slot = program["inputs"]["open"][0]
    return [t for t in range(4*(ctx["cells"]+1)+1)
            if runner.step([(slot, ctx.get("cut", False))])[0] == "1"]


def intervals(ctx, hits):
    from autobrain.dna.parity import gaps
    return gaps(hits)


def patches(ctx):
    from playground.highlife.train import PATCHES
    return PATCHES.copy()


def examples(ctx, bits):
    from erasure.projection import learn, predict
    import numpy as np
    known = json.loads((ROOT/"erasure/examples.json").read_text())
    seen = list(map(int, known))
    labels = np.array(list(known.values()))
    guesses = predict(learn(bits[seen], labels), bits)
    guesses[seen] = labels
    return guesses


def supervised(ctx, bits):
    from playground.highlife.train import Y
    return Y.copy()


@lru_cache(maxsize=1)
def develop():
    return worker("playground/highlife/bench.cjs", {}, "grow", "11")


def colony(ctx, bits):
    model = develop()["model"]
    if bits.shape != (512, 9) or {node["id"] % bits.shape[1] for node in model["nodes"]} != set(range(9)):
        raise ValueError("Missing receptor")
    return model


def traces(ctx, model, bits):
    import numpy as np
    if model != develop()["model"]:
        raise ValueError("Unknown colony")
    codes = bits @ (1 << np.arange(9))
    return np.asarray(develop()["x"])[codes]


def fitter(ctx):
    from playground.highlife.readout import fit
    return fit


def readout(ctx, fit, history, labels, model):
    import numpy as np
    ids = np.flatnonzero(labels)
    x = np.c_[history, np.ones(len(history))]
    weights, *_ = fit(x[ids], labels[ids])
    return dict(model, weights=weights.tolist())


GENOME = "volumes/genome.py"
PARITY = "autobrain/dna/parity.py"
BENCH = "playground/highlife/bench.cjs"
BRAIN = "playground/highlife/brain.js"
TRAIN = "playground/highlife/train.py"
FREEZE = "erasure/freeze.py"
EVIDENCE = "erasure/evidence.json"
OPS = (
    Supplier("lattice", GENOME, "grid", (), lambda c: tuple((i, 0) for i in range(c["cells"]))),
    Supplier("fold", GENOME, "ring", ("grid",), fold),
    Supplier("unit", GENOME, "circuit", ("ring",), plain),
    Supplier("lag", PARITY, "circuit", ("ring",), switch),
    Supplier("pulse", "volumes/engine.py", "hits", ("circuit",), pulse),
    Supplier("intervals", PARITY, "gaps", ("hits",), intervals),
    Supplier("sensors", TRAIN, "bits", (), patches),
    Supplier("projection", "erasure/projection.py", "labels", ("bits",), examples),
    Supplier("supervised", TRAIN, "labels", ("bits",), supervised),
    Supplier("develop", BENCH, "colony", ("bits",), colony),
    Supplier("trace", BRAIN, "history", ("colony", "bits"), traces),
    Supplier("fit", "playground/highlife/readout.py", "linear-reader", (), fitter),
    Supplier("player", FREEZE, "player", ("linear-reader", "history", "labels", "colony"), readout),
)


def clock(plan, sizes=(8,)):
    observed = {}
    for n in sizes:
        for slow in (False, True):
            values = execute(plan, cells=n, slow=slow)
            gaps = values["gaps"]
            if len(gaps) < 4 or len(set(gaps)) != 1 or values["hits"][0] != 0:
                raise ValueError("Unstable clock")
            observed[f"{n}-{int(slow)}"] = gaps[0]
    return observed


def verify_clock(plan):
    sizes = (4, 6, 10, 12, 14)
    got = clock(plan, sizes)
    if got != {f"{n}-{d}": n+d for n in sizes for d in (0, 1)}:
        raise ValueError("Unseen clock mismatch")
    for n in sizes:
        if execute(plan, cells=n, slow=True, cut=True)["hits"] != [0]:
            raise ValueError("Severed loop still flashes")
    return dict(periods=got, cut_only_initial=len(sizes))


def player(plan, fresh=False):
    import numpy as np
    values = execute(plan)
    board = (np.random.default_rng(12871).random((13, 13)) < .36).astype(int) if fresh else np.empty((0, 0))
    data = worker("insight/player.cjs", dict(model=values["player"],
                  patches=values["bits"].tolist(), board=board.tolist()))
    # Evaluator uses a direct neighbourhood count, outside training and play.
    truth = [int(i.bit_count() in ((3, 4) if i & 16 else (3, 6))) for i in range(512)]
    errors = {key: sum(a != b for a, b in zip(data[key], truth, strict=True))
              for key in ("read", "cut", "sever")}
    if not fresh:
        return dict(intact=errors["read"], cut=errors["cut"])
    if errors != dict(read=0, cut=170, sever=173) or len(data["steps"]) != 24:
        raise ValueError("Reader or control mismatch")
    for step in data["steps"]:
        count = sum(np.roll(board, (i, j), (0, 1)) for i in (-1, 0, 1)
                    for j in (-1, 0, 1) if i or j)
        board = np.where(board, np.isin(count, (2, 3)), np.isin(count, (3, 6))).astype(int)
        if not np.array_equal(step, board):
            raise ValueError("Feedback mismatch")
    # Compare the composed joins against the existing independent writer too.
    from erasure.freeze import freeze
    training = json.loads((ROOT/"erasure/examples.json").read_text())
    reference = freeze(values["bits"], np.array(list(map(int, training))),
                       np.array(list(training.values())), develop())
    if values["player"] != reference:
        raise ValueError("Composed reader differs from the original writer")
    return dict(errors=errors, fresh_ticks=24, seed=12871, writer_equal=True,
                labelled=int(np.count_nonzero(values["labels"])))
