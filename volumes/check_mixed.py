"""Run python -m volumes.check_mixed with CPU PyTorch."""
import torch

from .artifacts import TOLERANCE, read
from .field_board import compile_board
from .mixed import RelayFly
from .tensor_ir import BOARDS, original
from .torch_board import BatchedBoard


def check():
    try:
        RelayFly(axis=None)
    except ValueError:
        pass
    else:
        raise AssertionError("Implicit axis accepted")
    x, y = RelayFly(axis="x"), RelayFly(axis="y")
    board = compile_board(original("fly"))
    names = list(board["program"]["outputs"])
    worst = difference = 0.
    for case in read(BOARDS / "relay.replay.json")["cases"]:
        for _ in range(2):
            x.reset()
            y.reset()
            reference = BatchedBoard(board, 1, "cpu")
            for row in case["ticks"]:
                drives = {k: [0., 0.] for k in x.external}
                a, b = [m.step(row["inputs"]["signal"], drives) for m in (x, y)]
                inputs = dict(drives, eye=[row["outputs"]["first"], 0.])
                drive = torch.tensor([[inputs[k] for k in reference.input_names]], dtype=torch.float64)
                expected = reference.step(drive)[0]
                actual = torch.tensor([a[k] for k in names], dtype=torch.float64)
                torch.testing.assert_close(actual, expected, rtol=0, atol=TOLERANCE)
                worst = max(worst, (actual-expected).abs().max().item())
                assert all(a[k] == b[k] for k in ("climb", "turn"))
                difference = max(difference, *(abs(i-j) for i, j in zip(a["lean"], b["lean"])))
    assert difference > TOLERANCE
    print("Max reference error", worst, "max lean axis difference", difference)


if __name__ == "__main__":
    check()
