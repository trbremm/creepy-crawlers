"""First arrivals in a growing triangle. Run python -B -S -m volumes.pascal_probe."""
import json
import sys
from math import comb, fsum

from .field_board import compile_board
from .portable import FieldRunner
from .tensor_ir import original


def one_relay():
    spec = original("relay")
    wire = spec["modules"]["wire"]
    wire["nodes"] = {"head": wire["nodes"]["head"]}
    wire["outputs"] = {"first": wire["outputs"]["first"]}
    return FieldRunner(compile_board(spec))


def triangle(pulse, depth, edge, runner):
    # Each node replays its complete input prefix from reset through arrival.
    # A relay reads the previous tick, so the final input cannot affect arrival.
    row = [[pulse]]
    background = [0.]
    for n in range(1, depth + 1):
        children = []
        if edge == "quiet":
            row = [background] + row + [background]
        for k in range(n + 1):
            parents = row[k:k+2] if edge == "quiet" else row[max(0, k-1):k+1]
            divisor = len(parents) if edge == "present" else 2
            inputs = [sum(pair)/divisor for pair in zip(*parents)]
            if runner is None:
                outputs = [0.] + inputs
            else:
                runner.reset()
                outputs = [runner.step({"signal": x})["first"] for x in inputs + [0.]]
            children.append(outputs)
        if edge == "quiet":
            if runner is None:
                background = [0.] + background
            else:
                runner.reset()
                background = [runner.step({"signal": x})["first"] for x in background + [0.]]
        row = children
        yield [trace[-1] for trace in row]


def experiment(depth=16):
    relay = one_relay()
    for kernel, runner in (("delay", None), ("relay_avg_s3", relay)):
        for edge in ("half", "present", "quiet"):
            def grow(x):
                return triangle(x, depth, edge, runner)

            quiet = list(grow(0.))
            for pulse in (1/128, -1/128, 1., -1., 1/8192, -1/8192):
                for n, (raw, base) in enumerate(zip(grow(pulse), quiet, strict=True), 1):
                    delta = [a-b for a, b in zip(raw, base)]
                    mass = fsum(delta)
                    shape = [x/mass for x in delta]
                    target = [comb(n, k)/2**n for k in range(n+1)]
                    error = fsum(abs(a-b) for a, b in zip(shape, target))/2
                    assert delta == delta[::-1]
                    if edge == "present":
                        assert len(set(delta)) == 1
                    elif runner is None:
                        assert mass == pulse and error == 0
                    yield dict(kernel=kernel, edge=edge, pulse=pulse, depth=n,
                               raw=raw, quiet=base, mass=mass, error=error)


if __name__ == "__main__":
    rows = list(experiment())
    if sys.argv[1:] == ["--summary"]:
        print("edge     pulse     gain       error(+)    error(-)    error(+ minus -)")
        for edge in ("half", "present", "quiet"):
            pairs = [r for r in rows if r["depth"] == 16 and r["edge"] == edge
                     and r["kernel"] == "relay_avg_s3"]
            for pos, neg in zip(pairs[::2], pairs[1::2], strict=True):
                x = pos["pulse"]
                assert x == -neg["pulse"]
                diff = [a-b for a, b in zip(pos["raw"], neg["raw"])]
                total = fsum(diff)
                error = fsum(abs(v/total - comb(16, k)/2**16)
                             for k, v in enumerate(diff))/2
                print(f"{edge:8} {x:9.6g} {pos['mass']/x:8.4f} "
                      f"{pos['error']:11.5g} {neg['error']:11.5g} {error:11.5g}")
    else:
        print(json.dumps(rows, allow_nan=False, indent=1))
