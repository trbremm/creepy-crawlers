"""Freeze mixed replay from recorded relay readings and independent CPU Torch fly."""
import torch

from .artifacts import read, write
from .field_board import compile_board
from .tensor_ir import BOARDS, original
from .torch_board import BatchedBoard


def reference():
    fly = compile_board(original("fly"))
    rows = read(BOARDS / "fly.replay.json")["cases"][0]["ticks"]
    cases = []
    for case in read(BOARDS / "relay.replay.json")["cases"]:
        model = BatchedBoard(fly, 1, "cpu")
        ticks = []
        for i, row in enumerate(case["ticks"]):
            first = row["outputs"]["first"]
            drives = dict(rows[i % len(rows)]["inputs"])
            drives.pop("eye")
            inputs = dict(eye=[first, 0.], **drives)
            batch = torch.tensor([[inputs[k] for k in model.input_names]], dtype=torch.float64)
            outputs = dict(zip(fly["program"]["outputs"], model.step(batch)[0].tolist()))
            ticks.append(dict(inputs=dict(**row["inputs"], **drives), outputs=dict(first=first, **outputs)))
        cases.append(dict(name=case["name"], ticks=ticks))
    return dict(parts={k: original(t)["part"] for k, t in
                       [("shelf_relay", "relay"), ("fly_field_adder", "fly")]}, cases=cases)


if __name__ == "__main__":
    write(BOARDS / "mixed.replay.json", reference())
