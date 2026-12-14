"""Frozen positional attention. Rows are receivers and columns are sources."""
import torch
from torch import nn
from torch.nn.functional import scaled_dot_product_attention


class SignedAttention(nn.Module):
    """Map (..., sources) to (..., receivers) with two fixed attention heads."""

    def __init__(self, matrix):
        super().__init__()
        w = torch.as_tensor(matrix, dtype=torch.float64).detach()
        if w.ndim != 2 or not w.numel() or not w.isfinite().all():
            raise ValueError("Expected a finite nonempty matrix")
        mass = torch.stack((w, -w)).relu()
        gains = mass.sum(-1)
        # Empty sign rows attend uniformly with zero output gain.
        self.register_buffer("position", mass.log().masked_fill(gains[..., None] == 0, 0))
        self.register_buffer("gain", torch.stack((gains[0], -gains[1])))

    def forward(self, x):
        heads, rows, cols = self.position.shape
        if x.shape[-1] != cols:
            raise ValueError(f"Expected {cols} source tokens")
        # No content score. Only relative connectivity determines the logits.
        # With fixed logits, independent examples can share the attention map
        # as separate value channels, including the scanner's 1024 inputs.
        v = x.reshape(-1, cols).T.expand(heads, -1, -1)
        y = scaled_dot_product_attention(
            x.new_zeros(heads, rows, 1), x.new_zeros(heads, cols, 1),
            v, attn_mask=self.position)
        return (y * self.gain[..., None]).sum(0).T.reshape(*x.shape[:-1], rows)
