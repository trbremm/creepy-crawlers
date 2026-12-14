"""Compile the two trained field kernels into recurrent attention blocks."""
import torch
from torch import nn

from volumes.mixed_board import MixedRunner
from volumes.portable import FieldRunner
from .attention import SignedAttention


class FieldBlock(nn.Module):
    """Explicit state. Inputs are (..., 2) for dip with zero y, or (..., 4)."""

    def __init__(self, part):
        super().__init__()
        w = part["weights"]
        self.alpha = part["alpha"]
        self.dip = part["kernel"] == "shelf_relay"
        if not self.dip and part["kernel"] != "fly_field_adder":
            raise ValueError("Unknown field kernel")
        self.size = w["n"]
        links = w["W"]
        matrix = torch.zeros(self.size, self.size, dtype=torch.float64)
        matrix.index_put_((torch.tensor(links["i"]), torch.tensor(links["j"])),
                          torch.tensor(links["w"], dtype=matrix.dtype), accumulate=True)
        self.mix = SignedAttention(matrix)
        for name, key in (("bias", "base"), ("self_gain", "A")):
            self.register_buffer(name, torch.tensor(w[key], dtype=matrix.dtype))
        self.register_buffer("field", torch.tensor(w["isf"], dtype=torch.bool))
        writer = torch.tensor(w["fa"], dtype=matrix.dtype)
        if not self.dip:
            writer = torch.cat((writer, torch.tensor(w["fb"], dtype=matrix.dtype)), 1)
        self.register_buffer("writer", writer)
        reader = torch.tensor(w["rd"], dtype=matrix.dtype)
        reader[torch.tensor(w["sl"]) != 1] = 0
        if self.dip:
            reader[:, 1] = 0
        self.register_buffer("reader", reader)

    def forward(self, old, drives):
        # The previous field is still visible while the next field is written.
        proposal = (self.mix(old) + self.self_gain * old + self.bias).tanh()
        new = torch.where(self.field, drives @ self.writer.T,
                          old + self.alpha * (proposal - old))
        return new, new @ self.reader


class AttentionRunner(FieldRunner):
    """Reuse only the validated port schedule and delay ring from FieldRunner."""

    def __init__(self, board):
        self.block = FieldBlock(board["part"])
        super().__init__(board)

    def reset(self):
        super().reset()
        self.states = {k: self.block.bias.new_zeros(self.block.size) for k in self.states}

    def _cell(self, dest, x, y=None):
        drives = self.block.bias.new_tensor(x if y is None else (*x, *y))
        self.states[dest], out = self.block(self.states[dest], drives)
        return tuple(out.tolist())


def runner(board):
    if board["format"] == "mixed-board-v1":
        return MixedRunner(board, cell_factory=AttentionRunner)
    return AttentionRunner(board)
