"""Three radial transducers. Only geometry and frozen weights enter compilation."""
import numpy as np
import torch
from torch import nn

from agent_shelf.information import branch_geometry, raw_volume_geometry
from volumes.shelves import PARTS, inventory, select
from .attention import SignedAttention


class RadialBlock(nn.Module):
    """Attention over input patches, pointwise tanh, mean pool, linear readout."""

    def __init__(self, basis, weights):
        super().__init__()
        w = torch.as_tensor(basis, dtype=torch.float64) @ weights["curves"].double()
        self.mix = SignedAttention(w.transpose(1, 2).flatten(0, 1))
        self.register_buffer("bias", weights["bias"].double())
        self.register_buffer("read", weights["read"].double())

    def forward(self, x):
        h = self.mix(x).unflatten(-1, (-1, self.bias.numel()))
        return (h + self.bias).tanh().mean(-2) @ self.read

    def bits(self, x):
        """Reader or branch. Last dimension is three binary lanes."""
        return (self(2 * x.double() - 1) > 0).long()

    def scan(self, phase, byte):
        """Scanner. Broadcast integer phase and seven-bit ASCII tensors."""
        phase, byte = torch.broadcast_tensors(phase.long(), byte.long())
        if ((byte < 0) | (byte > 127)).any():
            raise ValueError("Expected ASCII")
        bits = (byte[..., None] >> torch.arange(7, device=byte.device)) & 1
        lanes = torch.cat((2 * bits - 1, nn.functional.one_hot(phase, 8)), -1)
        return tuple(z.argmax(-1) for z in self(lanes.double()).split((8, 11), -1))


def radial(job, seed=11):
    placement = {"reader": 109, "branch": 106, "raw": 111}[job]
    name = f"hive_{job}_s{seed}"
    if not any(p["id"] == name for p in select(inventory(), status="ready", job=job)):
        raise ValueError(f"No ready radial part {name}")
    geometry = raw_volume_geometry if job == "raw" else branch_geometry
    basis = geometry.links(np.random.default_rng(placement), 1)
    weights = torch.load(PARTS / (name + ".pt"), map_location="cpu", weights_only=True)
    return RadialBlock(basis, weights)
