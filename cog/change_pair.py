"""Frozen two-timescale observer. Input shape is (ticks, independent channels)."""
import numpy as np
import torch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "library"))
import twoway as tw


class ChangePair:
    def __init__(self, width, part="twoway_s2"):
        assert not tw.DN.JIT1
        weights = tw.lib.load(part)
        self.tapes = [tw.Tape(weights, length, 1., 0, width) for length in (3, 11)]
        self.forward = torch.ones(width, dtype=torch.bool)

    @torch.no_grad()
    def step(self, sample):
        x = torch.as_tensor(sample, dtype=torch.float32)
        if x.shape != self.forward.shape or not torch.isfinite(x).all() or x.abs().max() > 1:
            raise ValueError("Supply one finite normalized scalar per channel in [-1,1]")
        short, long = (tape.step(self.forward, x * tw.FULL)[..., 0].mean(1)
                       for tape in self.tapes)
        return torch.stack((short, long, short - long), dim=1).numpy()

