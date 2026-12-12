"""Compare equal-delay relay chains with an explicit test-only gain at the seam."""
from .portable import FieldRunner
from .field_board import compile_board
from .tensor_ir import original


def trace(board, gain, pulse):
    child, parent = FieldRunner(board), FieldRunner(board)
    for t in range(24):
        value = child.step({"signal": pulse if t == 0 else 0.0})["first"]
        yield parent.step({"signal": gain * value})["first"]


def measure(board, gain, pulse):
    response = [a-b for a, b in zip(trace(board, gain, pulse), trace(board, gain, 0))]
    return next(i for i, x in enumerate(response) if abs(x) > 1e-10), max(map(abs, response))


if __name__ == "__main__":
    spec = original("relay")
    root = spec["modules"]["wire"]
    root["nodes"] = {"head": root["nodes"]["head"]}
    root["outputs"] = {"first": root["outputs"]["first"]}
    board = compile_board(spec)
    for pulse in (-0.625, -0.125, 0.125, 0.625):
        t, peak = measure(board, 1, pulse)
        u, half = measure(board, 0.5, pulse)
        print(pulse, t, u, peak, half, half/peak)
