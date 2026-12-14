"""Compile a message for the next stop question. Run python -m language_shelf.stop_wire."""
import argparse
import json
from itertools import permutations, product

from volumes.calculus import Vertex, fold, graph, pure, witness
from volumes.history import minimum
from volumes.memory_classes import transition
from .check import BITS, sentences
from .clause import BASE, PAUSE, STOP, Scene, build, parse

PAIRS = tuple(permutations(range(3), 2))
BIT = (0, 1)


def codebook(questions):
    """Probe a reset Scene. The all-zero row also codes inactive ticks."""
    rows = {None: (0,) * len(questions)}
    texts = {(a, b, mode): t for t, a, b, mode, passive in sentences() if not passive}
    for pair in PAIRS:
        answers = []
        for a, b in questions:
            scene = Scene()
            scene.tick(texts[*pair, "plain"])
            answers.append(scene.tick(texts[a, b, "stop"])["supported"])
        rows[pair] = tuple(answers)
    decoder = tuple(dict.fromkeys(rows.values()))
    return {p: decoder.index(row) for p, row in rows.items()}, decoder


def source(questions):
    """Both voices, every hunger mask at every tick, fixed positions."""
    p = build()
    names = tuple(p["inputs"])
    start, tick, _ = transition(p, names)
    ports = [list(p["outputs"]).index(k) for k in ("active", "actor", "target", "supported")]
    events = {}
    for text, a, b, mode, _ in [("", None, None, "blank", False), *sentences()]:
        if mode == "stop" and (a, b) not in questions:
            continue
        for bits in BITS:
            data = dict(parse(text), askTarget=False, p0=2, p1=7, p2=-4,
                        **{f"h{i}": int(x) for i, x in enumerate(bits)})
            events[text, bits] = tuple(data[n] for n in names)

    def step(state, event):
        after, outputs = tick(state, events[event])
        active, a, b, support = (int(outputs[i]) for i in ports)
        return after, ((a, b) if active else None, support)

    return Vertex(tuple(events), tuple(product((None, *PAIRS), BIT)), start, step, "clause")


def study(k):
    questions = PAIRS[:k]
    encode, decode = codebook(questions)
    original = source(questions)
    edges = graph(original)

    # The public wire says blank, ordinary write or which stop. Count it separately.
    public = {t: questions.index((a, b)) if mode == "stop" else -1
              for t, a, b, mode, _ in sentences() if mode != "stop" or (a, b) in questions}
    public[""] = -2
    packets = tuple(product(range(-2, k), range(len(decode))))

    def sender(state, event):
        (pair, _), after = edges[state][event]
        return after, (public[event[0]], encode[pair])

    def direct(state, event):
        (_, result), after = edges[state][event]
        return after, result

    def latch(state, packet):
        previous, held = state
        op, message = packet
        answer = held if op == -2 else (0 if op == -1 else decode[previous][op])
        return (message, answer), answer

    tx = Vertex(original.inputs, packets, original.start, sender, "sender")
    rx = Vertex(packets, BIT, (encode[None], 0), latch, "latch")
    reference = target = Vertex(original.inputs, BIT, original.start, direct, "direct")
    rise = Vertex(BIT, BIT, 0, lambda s, x: (x, int(x > s)), "onset")
    stages = []
    child = tx
    for name, consumer in (("message", None), ("support", rx), ("onset", rise)):
        if consumer:
            child = child.then(consumer)
        reduced = fold(child, name)
        stages.append([name, len(reduced.classes), len(set(reduced.classes.values()))])
        child = reduced.vertex
        if consumer:
            if name == "onset":
                target = target.then(rise)
            diff = witness(target, child)
            if diff is not None:
                raise AssertionError(diff)
    flat = tx.then(rx).then(rise)
    cut = tx.then(pure(packets, packets, lambda p: (p[0], 0), "cut")).then(rx)
    return dict(questions=k, messages=len(decode), public=k+2, inputs=len(tx.inputs),
                original=len(edges), stages=stages, flat=len(graph(flat)),
                direct=len(graph(target)), cut=witness(reference, cut))


def bounded():
    events = dict(F=(BASE, "000"), G=(PAUSE, "000"), M=("The beetle follows the moth", "000"),
                  S=(STOP, "000"), H=("", "100"), A=("", "000"))
    alphabet = tuple(events)
    samples = {}
    rows = []
    for depth in range(1, 6):
        fresh = {}
        for word in product(alphabet, repeat=depth):
            scene = Scene()
            for x in word:
                out = scene.tick(*events[x])
            fresh[word] = out["supported"]
        if samples:
            misses = [[w for w, y in fresh.items() if v.run(w)[-1] != y]
                      for v in (m.first, m.last)]
            rows.append(dict(depth=depth-1, states=len(m.representatives), next=len(fresh),
                             misses=[len(f) for f in misses],
                             examples=["".join(f[0]) if f else None for f in misses]))
        samples.update(fresh)
        if depth < 5:
            m = minimum(alphabet, samples)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=int, choices=range(1, 7))
    args = parser.parse_args()
    if args.questions:
        print(json.dumps(study(args.questions), indent=2))
    else:
        print(json.dumps(dict(bounded=bounded(), transfer=[study(k) for k in range(1, 7)]), indent=2))
