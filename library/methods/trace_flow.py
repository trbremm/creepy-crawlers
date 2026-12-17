"""Which part of a trace join matters to the next reader? Offline, integer pairs only."""
from dataclasses import dataclass
from itertools import product
import argparse
import json
from pathlib import Path

from . import chomsky_trace, interpreter, primitive


@dataclass(frozen=True)
class Summary:
    count: int = 0
    total: int = 0
    squares: int = 0
    last: int | None = None

    def then(self, right):
        return Summary(self.count + right.count, self.total + right.total,
                       self.squares + right.squares, right.last if right.count else self.last)

    def moments(self):
        return self.count, self.total, self.squares


def metrics(moments):
    from math import sqrt
    n, total, squares = moments
    if not n:
        return None
    return dict(bias=total/n, rmse=sqrt(squares/n),
                spread=sqrt(n*squares-total*total)/n)


def summarize(rows):
    result = Summary()
    for x, y in rows:
        if type(x) is not int or type(y) is not int:
            raise ValueError("This exact bench requires integer pairs")
        error = y-x
        result = result.then(Summary(1, error, error*error, error))
    return result


def signatures(joins, original, selected):
    """Interpret the learned buffer expressions over summaries instead of row lists."""
    buffers = {"in": original, "out": selected}
    results = {}
    # Visit the output-only case first so refinement preserves the first bit.
    for word, expression in sorted(joins.items(), key=lambda pair: pair[1].count("+")):
        state = Summary()
        for block in expression.split("+"):
            state = state.then(buffers[block])
        results[word] = state
    return results


def groups(values):
    classes = {}
    for name, value in values.items():
        classes.setdefault(value, []).append(name)
    return list(classes.values())


def receive(options, ask, ordered=False):
    """The receiver has summaries for the two blocks but never sees the join word."""
    values = {word: s if ordered else s.moments() for word, s in options.items()}
    # Each question requests a membership bit. The last class is implicit.
    classes = groups(values)
    for group in classes[:-1]:
        bit = ask(tuple(group))
        if type(bit) is not bool:
            raise ValueError("Expected one membership bit")
        if bit:
            return values[group[0]]
    return values[classes[-1][0]]


def transmit(options, word, ordered):
    if word not in options:
        raise ValueError("Unknown join")
    bits = []

    def ask(group):
        bit = word in group
        bits.append(int(bit))
        return bit

    answer = receive(options, ask, ordered)
    return answer, bits


def panel():
    for length in range(4):
        for rows in product(((0, 7), (1, 3), (0, -4)), repeat=length):
            yield list(rows)


def bench(school=None):
    programs = {}
    if school is not None:
        def collect(seed, program):
            key = tuple(program["selector"] + program["stages"])
            programs[key] = program

        chomsky_trace.bench(school, on_program=collect)
    else:
        for selector, stages in product(primitive.selectors(), product(*primitive.STAGES)):
            programs[tuple(selector) + stages] = dict(selector=selector, stages=list(stages))
    joins = interpreter.load()["joins"]
    only = next(word for word, expr in joins.items() if expr == "out")
    run = interpreter.runner()
    forms = {tuple(chomsky_trace.scan(key)) for key in programs}
    if len(forms) != 306 or len(programs) != 918:
        raise ValueError("Incomplete trace language")
    counts = dict(cases=0, moment_bits=0, ordered_bits=0, extra_bits=0)
    classes = {}
    witness = {}
    for shape in sorted(forms):
        for rows, k in product(panel(), (1, 2, 4)):
            def evaluate(word):
                key = (*shape[:-3], word, *shape[-2:])
                return run(dict(name="echo", **programs[key]), rows, k)

            selected = evaluate(only)
            options = signatures(joins, summarize(rows), summarize(selected))
            for word in joins:
                actual = summarize(evaluate(word))
                moments, plain = transmit(options, word, False)
                ordered, detail = transmit(options, word, True)
                if actual != ordered or actual.moments() != moments or detail[:len(plain)] != plain:
                    raise ValueError(f"Abstraction failed for {shape} {word} {rows} {k}")
                counts["cases"] += 1
                counts["moment_bits"] += len(plain)
                counts["ordered_bits"] += len(detail)
                counts["extra_bits"] += len(detail)-len(plain)
            if shape == ("keep","first","join","once","copy") and rows == [(0,7),(1,3)] and k == 1:
                classes = dict(moments=groups({w: s.moments() for w, s in options.items()}),
                               ordered=groups(options))
                witness = {w: dict(moments=s.moments(), metrics=metrics(s.moments()), last=s.last,
                                   bits=transmit(options, w, True)[1]) for w, s in options.items()}
    return dict(source="pupil" if school else "enumeration", shapes=len(forms),
                programs=len(programs), **counts, classes=classes, witness=witness)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--school", type=Path, help="trusted Chomsky checkout for three-seed parsing")
    args = parser.parse_args()
    print(json.dumps(bench(args.school.resolve() if args.school else None), indent=2))
