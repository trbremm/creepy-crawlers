"""One field followed by independent copies of a cylinder part. Batch one."""
from copy import deepcopy
import torch
from library.port import Strip, K
from . import load


class Chain:
    def __init__(self, name, length=12, **settings):
        first = load(name, **settings)
        self.parts = [deepcopy(first) for _ in range(length)]
        if not self.parts or self.parts[0].key != "base":
            raise ValueError("expected at least one base-drive cylinder")
        self.strip = Strip([None] + [p.source for p in self.parts])
        self.h = self.strip.zeros(1)

    @torch.no_grad()
    def step(self, arrow, seconds=.02, bypass=False):
        for i, p in enumerate(self.parts, 1):
            sl = slice(i*K, (i+1)*K)
            p.material.advance(self.h[0, sl].numpy(), seconds)
            self.strip.base[sl] = p.weights(bypass)["base"]
        self.h, y = self.strip.step(self.h, torch.tensor([[arrow]], dtype=torch.float32))
        return y[0, 1:].numpy()

    def save(self):
        return dict(h=self.h.tolist(), parts=[p.save() for p in self.parts])

    def restore(self, state):
        h = torch.tensor(state["h"], dtype=self.h.dtype)
        if h.shape != self.h.shape or not torch.all(abs(h) <= 1):
            raise ValueError("invalid strip state")
        parts = deepcopy(self.parts)
        for p, saved in zip(parts, state["parts"], strict=True):
            p.restore(saved)
        self.parts, self.h = parts, h
