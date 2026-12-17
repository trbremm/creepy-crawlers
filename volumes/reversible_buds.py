"""Opt-in local turnover for Growing. Only new leaf pairs can retract."""
import math
import torch
from .somatic_buds import Growing, LIMIT


class Reversible(Growing):
    def __init__(self, *args, floor=.0004, patience=96, gate=True, protect=True, **kwargs):
        if not math.isfinite(floor) or floor < 0:
            raise ValueError("floor must be finite and nonnegative")
        if type(patience) is not int or patience < 1:
            raise ValueError("patience must be a positive tick count")
        super().__init__(*args, **kwargs)
        self.gate = gate
        self.protect = protect
        self.floor = floor
        self.patience = patience
        self.quiet = torch.zeros_like(self.parents)
        self.retired = torch.zeros_like(self.count)

    def _plastic_signal(self):
        if not self.protect or not self.floor:
            return self.signal
        # Preserve small signed changes, but a collapsing local wave
        # should not overwrite the old bend throughout a long silence.
        fading = (self.fast < self.floor) | (2*self.fast < self.slow)
        return self.signal.masked_fill(fading, 0)

    def _growth_pressure(self):
        # A fading slow trace can push bend past its limit long after
        # motion dies. Do not spend or bank that overflow on a quiet edge.
        if self.gate:
            self.accum.masked_fill_(self.fast < self.floor, 0)
        return self.accum

    def wave(self, force):
        super().wave(force)
        # No learning dose is needed for an idle edge to disappear.
        energy = self.fast[:, self.n:].reshape(self.B, LIMIT, 2).mean(2)
        idle = (self.parents >= 0) & (energy < self.floor)
        self.quiet.add_(1).mul_(idle)
        due = self.quiet >= self.patience
        if not due.any():
            return
        for r in due.any(1).nonzero().flatten().tolist():
            n = int(self.count[r])
            parent = self.parents[r, :n]
            leaves = due[r, :n].clone()
            leaves[(parent[parent >= self.n] - self.n) // 2] = False
            if leaves.any():
                self._compact(r, (~leaves).nonzero().flatten())
        self.refresh()

    def _compact(self, r, keep):
        """Stable packing preserves parent order and all surviving wave state."""
        old = int(self.count[r])
        size = len(keep)
        tail = slice(self.n, self.n + 2*old)
        live = slice(self.n, self.n + 2*size)
        edges = self.n + (2*keep[:, None] + torch.arange(2, device=keep.device)).flatten()
        for attr in ('x', 'v', 'fast', 'slow', 'signal', 'bend', 'accum', 'active'):
            field = getattr(self, attr)[r]
            values = field[edges]
            field[tail] = 0
            field[live] = values
        # Original edges and nodes keep their indices. Each bud owns one node.
        remap = torch.arange(self.D, device=keep.device)
        remap[edges] = torch.arange(self.n, self.n + 2*size, device=keep.device)
        parents = remap[self.parents[r, keep]]
        endpoints = self.end[r, edges]
        nodes = torch.arange(48 + LIMIT, device=keep.device)
        nodes[48 + keep] = torch.arange(48, 48 + size, device=keep.device)
        self.end[r, tail] = 0
        self.end[r, live] = nodes[endpoints]
        for field, empty in ((self.when, -1), (self.quiet, 0)):
            values = field[r, keep]
            field[r, :old] = empty
            field[r, :size] = values
        self.parents[r, :old] = -1
        self.parents[r, :size] = parents
        self.count[r] = size
        self.retired[r] += old - size

    def resume(self, path):
        """Load a trusted bud_life.snapshot into a fresh matching CPU host."""
        import numpy as np
        with np.load(path, allow_pickle=False) as data:
            if int(data['version']) != 1 or data['quiet'].shape != self.quiet.shape:
                raise ValueError("incompatible turnover snapshot")
            self.t, self.w = int(data['t']), int(data['w'])
            for key in data.files:
                if key not in ('version', 'g', 't', 'w', 'strain', 'last', 'mature'):
                    if key not in vars(self):
                        raise ValueError(key)
                    setattr(self, key, torch.from_numpy(data[key]))
        self.rest = self.bend[:, :self.n].view(self.B, 1, 1, self.n)
        self.strain = self.signal[:, :self.n].view(self.B, 1, 1, self.n)
        self.refresh()
        self.mature = None
