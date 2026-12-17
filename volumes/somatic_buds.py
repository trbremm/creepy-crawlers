"""Local saturation and independent development of live, reciprocal springs."""

import numpy as np
import torch
from .simmer import Pool

LIMIT = 64


class Growing(Pool):
    def __init__(
        self, c, K, F, seed, lengths, bend, modes, device="cpu", threshold=1.0
    ):
        super().__init__(
            c, K, F, seed, lengths, bend, [m == "seam" for m in modes], device
        )
        self.modes = modes
        self.threshold = threshold
        self.B = len(modes)
        self.D = self.n + 2 * LIMIT
        self.rows = torch.arange(self.B, device=device)
        self.genes = torch.tensor(
            [m not in ("fixed", "tissue") for m in modes], device=device
        )
        self.tissue = torch.tensor(
            [m not in ("fixed", "genome", "random", "displaced") for m in modes],
            device=device,
        )
        if "unit" in modes:
            self.threshold = torch.tensor(
                [1.0 if m == "unit" else threshold for m in modes], device=device
            )
        self.count = torch.zeros_like(self.rows)
        self.denied = self.count.clone()
        self.parents = torch.full((self.B, LIMIT), -1, dtype=torch.long, device=device)
        self.when = self.parents.clone()
        self.old = self.n
        self.end = torch.zeros((self.B, self.D, 2), dtype=torch.long, device=device)
        self.end[:, : self.n] = torch.tensor(
            [b[:2] for b in c.board["bonds"]], device=device
        )
        self.active = torch.zeros((self.B, self.D), device=device)
        self.active[:, : self.n] = 1
        self.bend = torch.nn.functional.pad(self.rest.flatten(1), (0, 2 * LIMIT))
        self.rest = self.bend[:, : self.n].view(self.B, 1, 1, self.n)
        self.accum = torch.zeros_like(self.bend)
        self.peak = torch.zeros_like(self.count, dtype=torch.float)
        self.history = []
        self.t = 0
        self.refresh()
        self.cold()

    def cold(self):
        for name in ("x", "v", "fast", "slow", "signal"):
            setattr(self, name, torch.zeros_like(self.bend))
        self.pressure = None
        self.mature = None

    def refresh(self):
        self.a, self.b = self.end.unbind(2)
        d = self.bend.new_zeros(self.B, 48 + LIMIT)
        d.scatter_add_(1, self.a, self.active).scatter_add_(1, self.b, self.active)
        self.scale = 0.5 / d.clamp_min_(1)

    def wave(self, force):
        self.t += 1
        x = self.x
        v = self.v
        node = torch.zeros_like(self.scale)
        node.scatter_add_(1, self.a, x).scatter_add_(1, self.b, x)
        node *= self.scale
        stress = (
            0.93 * x
            - 0.85 * (node.gather(1, self.a) + node.gather(1, self.b)) * self.active
        )
        stress[:, : self.n] *= self.k.flatten()
        stress[:, : self.n] -= force @ self.F
        stress[:, : self.n] /= self.mass.flatten()
        v.mul_(0.92).sub_(stress)
        x.add_(v)
        energy = x.square() + v.square()
        self.fast.lerp_(energy, 0.25)
        self.slow.lerp_(energy, 0.015)
        self.signal = (self.fast - self.slow) / (self.fast + self.slow + 0.004)
        self.signal[:, : self.n] *= self.interior
        self.strain = self.signal[:, : self.n].view(self.B, 1, 1, self.n)
        self.accum.mul_(0.985)

    def sprout(self, rows, sites):
        if not len(rows):
            return
        slots = self.count[rows]
        ids = self.n + 2 * slots
        src = self.end[rows, sites]
        self.end[rows, ids, 0] = src[:, 0]
        self.end[rows, ids, 1] = 48 + slots
        self.end[rows, ids + 1, 0] = 48 + slots
        self.end[rows, ids + 1, 1] = src[:, 1]
        self.active[rows, ids] = 1
        self.active[rows, ids + 1] = 1
        self.parents[rows, slots] = sites
        self.when[rows, slots] = self.t
        self.count[rows] += 1
        self.refresh()

    def _growth_pressure(self):
        return self.accum

    def _plastic_signal(self):
        return self.signal

    def learn(self, dose):
        load = self._plastic_signal() * (dose[:, None] * self.c.board["material"]["plasticity"])
        load[:, : self.n] *= 1 + self.rna
        self.bend.add_(load)
        self.accum.add_((self.bend.abs() - 1).relu())
        self.bend.clamp_(-1, 1)
        self.mature = None
        self.charge += torch.nn.functional.pad(load[:, : self.n], (0, 1)).gather(
            1, self.tips
        )
        write = (self.charge.abs() >= 1) & self.genes[:, None]
        self.lengths += write.long()
        self.charge.masked_fill_(write, 0)
        high, site = self._growth_pressure().max(1)
        self.peak = torch.maximum(self.peak, high)
        fire = (high >= self.threshold) & self.tissue
        self.denied += (fire & (self.count >= LIMIT)).long()
        self.accum[self.rows, site] *= (~fire).float()
        emit = fire & (self.count < LIMIT)
        if hasattr(self, "matched"):
            target, source, offset = self.matched
            emit[target] = emit[source]
            site[target] = (site[source] + offset[:, self.t]) % (
                self.n + 2 * self.count[target]
            )
        self.sprout(self.rows[emit], site[emit])
        if hasattr(self, "clear"):
            clear = emit & self.clear
            for name in (
                "x",
                "v",
                "fast",
                "slow",
                "displacement",
                "momentum",
                "rna",
                "pressure",
            ):
                z = getattr(self, name)
                if z is not None:
                    z[clear] = 0
        if self.B < 1000:
            self.history.append(
                (self.t, write.cpu().numpy(), self.peak.cpu().numpy().copy())
            )
        self.refold()
        return emit

    def pull(self, drive):
        return self.port(self.rest, drive)
