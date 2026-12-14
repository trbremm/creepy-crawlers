"""Constructed scalar blocks for small dyadic signals and binary flag lanes."""
import torch
from torch import nn
from torch.nn.functional import scaled_dot_product_attention

from .attention import SignedAttention


class ScalarBlock(nn.Module):
    widths = dict(copy=1, add=2, half=1, mul=2, clip=2, threshold=3,
                  select=3, nonzero=1, latch=3)

    def __init__(self, op):
        super().__init__()
        self.op = op
        w = torch.eye(self.widths[op], dtype=torch.float64)
        if op == "add":
            w = w.sum(0, keepdim=True)
        elif op == "half":
            w = -w
        elif op == "mul":
            w = torch.tensor([[1., 1.], [1., -1.]])
        elif op == "latch":
            w = torch.tensor([[1., 1., -2.]])
        self.route = SignedAttention(w)

    def forward(self, x):
        if x.shape[-1] != self.widths[self.op]:
            raise ValueError("Wrong number of operands")
        if self.op == "select":
            # The flag masks one of two value tokens before the softmax.
            values = x[..., 1:].reshape(-1, 2, 1)
            mask = x[..., 0].bool().reshape(-1, 1, 1)
            return scaled_dot_product_attention(
                torch.zeros_like(values[:, :1]), torch.zeros_like(values), values,
                attn_mask=torch.cat((mask, ~mask), -1)).reshape(x.shape[:-1])
        a, *rest = self.route(x).unbind(-1)
        if self.op == "mul":
            return (a.square() - rest[0].square()) / 4
        if self.op == "clip":
            limit, = rest
            return -limit + (a + limit).relu() - (a - limit).relu()
        if self.op == "threshold":
            limit, power = rest
            return torch.where(a >= limit, power, torch.where(a <= -limit, -power, 0.))
        if self.op == "nonzero":
            return a.ne(0).to(x.dtype)
        if self.op == "latch":
            return a.relu() - (a - 1).relu()
        return a
