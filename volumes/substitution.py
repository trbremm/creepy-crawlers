"""Run the small diagram experiments. Use --attention for frozen PyTorch switches."""
import argparse
from itertools import product

from .calculus import Vertex, delay, fold, pure, substitutes, witness
from .diagrams import FieldRunner, compile_board, parse
from .engine import OPS

SIGNS = (-1, 1)
BITS = (0, 1)
PAIR = tuple(product(SIGNS, repeat=2))
wire = pure(SIGNS, SIGNS, int, "wire")
seam = pure(SIGNS, SIGNS, OPS["half"][2], "half turn")
fork = pure(SIGNS, PAIR, lambda x: (x, x), "copy")
first = pure(PAIR, SIGNS, lambda p: p[0], "first")
mirror = fork.then(wire.beside(seam))


def returned(v, lane):
    return v.close((".",), (1, 1), lambda event, sign: sign,
                   lambda pair: pair[lane]).then(first)


def finite():
    latch = Vertex(BITS, BITS, 0, lambda s, x: (s | x, s | x), "sticky")
    bit = pure(BITS, BITS, int, "bit")
    print("latch vs wire", latch.run((0, 1)), bit.run((0, 1)), witness(latch, bit))
    print("full vs first witnesses", witness(mirror, fork),
          witness(mirror.then(first), fork.then(first)))
    for lane in (0, 1):
        a, b = returned(mirror, lane), returned(fork, lane)
        print("return", lane, a.run("...."), b.run("...."), "witness", witness(a, b))
    for fill in SIGNS:
        print("slide to fill", fill, witness(delay(SIGNS, 1).then(seam),
                                             seam.then(delay(SIGNS, fill))))
    # A two-cell shift line, with the older sign available to a second reader.
    line = Vertex(SIGNS, PAIR, (1, 1), lambda s, x: ((x, s[0]), s), "two taps")
    for v in (line, line.then(first)):
        f = fold(v, "tap")
        print(v.label, len(f.classes), "->", len(set(f.classes.values())),
              "witness", witness(v, f.vertex))
    print("tap vs one register", witness(line.then(first), delay(SIGNS, 1)))


def decide(x):
    return (x >= .3) - (x <= -.3)


def relay():
    runner = FieldRunner(compile_board(parse("relay\npart one x\nx -> R -> y\ny => out")))
    for name, pulses in (("isolated", [(s*.625,) for s in SIGNS]),
                         ("reverse", [(s*.625, -s*.625) for s in SIGNS]),
                         ("weak", [(s*.3125,) for s in SIGNS])):
        gaps, failures = [], []
        for pulse in pulses:
            runner.reset()
            previous = 0.
            for t, x in enumerate(pulse + (0.,)*12):
                y = runner.step({"x": x})["out"]
                gaps.append(abs(y-previous))
                if decide(y) != decide(previous):
                    failures.append((pulse, t, y, previous))
                previous = x
        print(name, "ticks", len(gaps), "peak", max(gaps),
              "decision errors", len(failures), "first", failures[:1])
        yield name, len(gaps), max(gaps), failures


def sweep():
    levels = (0., -.25, .25, -.3125, .3125, -.625, .625)
    runner = FieldRunner(compile_board(parse("relay\npart one x\nx -> R -> y\ny => out")))
    measured = {}
    for a, b in product(levels, repeat=2):
        runner.reset()
        for x in (a, b, 0.):
            y = runner.step({"x": x})["out"]
        measured[a, b] = y
    errors = [(a, b, y) for (a, b), y in measured.items() if decide(y) != decide(b)]
    flips = [(a, b, measured[0., b], y) for (a, b), y in measured.items()
             if decide(y) != decide(measured[0., b])]
    print("tick 2 errors / 49", len(errors), errors[:1],
          "changes vs quiet predecessor / 42", len(flips), flips[:1])
    return errors, flips


def switches(seed):
    import torch
    from transformer_shelf.radial import radial
    from transformer_shelf.channel import WORLD

    block = radial("branch", seed)
    triples = tuple(WORLD)
    with torch.no_grad():
        x = torch.tensor(triples)
        raw = block(2*x.double()-1).reshape(-1).tolist()
        values = block.bits(x).reshape(-1).tolist()
    # Read the frozen block at all possible arguments, including internal calls.
    table = dict(zip(triples, values, strict=True))
    score = dict(zip(triples, raw, strict=True))
    def nested(row):
        f, a, b = row
        return f, table[row], b

    switch = pure(triples, BITS, table.get, "branch")
    # Keep f and b beside the inner switch, then restore the outer leg order.
    side = tuple(product(BITS, repeat=2))
    keep = pure(side, side, tuple, "keep")
    stage = switch.beside(keep)
    split = pure(triples, stage.inputs, lambda r: (r, (r[0], r[2])), "fork")
    join = pure(stage.outputs, triples, lambda p: (p[1][0], p[0], p[1][1]), "order")
    target = split.then(stage).then(join).then(switch)
    candidates = [(0, pure(triples, BITS, lambda r, i=i: r[i], f"wire {i}")) for i in range(3)]
    for legs in product(range(3), repeat=3):
        def choose(row, legs=legs):
            return table[tuple(row[i] for i in legs)]
        candidates.append((1, pure(triples, BITS, choose, f"switch{legs}")))
    results = substitutes(target, candidates)
    hits = [v.label for _, v, word in results if word is None]
    gap = max(abs(score[nested(row)]-score[row]) for row in triples)
    print(seed, "matches", hits, "of", len(results), "raw peak vs (0,1,2)", gap)
    # Make the adapters explicit. Swap constant leaves to reverse orientation.
    encode = pure(SIGNS, triples, lambda s: (int(s > 0), 1, 0), "to switch")
    decode = pure(BITS, SIGNS, lambda b: 2*b-1, "to sign")
    turn = encode.then(switch).then(decode)
    mixed = fork.then(wire.beside(turn))
    print("turn vs geometric half, open and returned",
          witness(turn, seam), witness(returned(mixed, 1), returned(mirror, 1)))
    return hits, gap, table, turn


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attention", action="store_true")
    args = parser.parse_args()
    finite()
    list(relay())
    sweep()
    if args.attention:
        for seed in (11, 29, 47):
            switches(seed)
