"""Effort layer for the biped (log 2026-12-09 effort): a slow body-layer level E, how hard the walk is right now. Two cues feed it:
the slope the body feels (the vestibular sense: gravity's direction against the floor under the feet, s['slope'], radians) and the speed
shortfall (command - body speed averaged over the layer's tick). It is not told WHY the walk is hard (slope, load, a weak part).
  u = clip(CS slope + CE shortfall, -.5, .5);   y <- clip(LAM y + (1 - LAM) u, -.5, .5);   E = y     (tick ETICK physics steps; 25 = 50 ms)
y is a unit-gain low-pass of u, an arrow in the port's range, so a trained cell can be it (biped/effort_cell.py, LAM .94 fixed).
The board uses E (brain.Walk): up (E > 0) it leans the torso KE_P E further forward and steps KE_A E shorter; down (E < 0) KE_PD, KE_AD
(a brake: lean back, longer steps); and asks for KE_V E more speed.
kinds: 'hand' = the low-pass exactly (scaffolding and teacher); 'part' = the trained cell; 'loop' = a shelf adder in a loop (control)."""
import os
import numpy as np

ETICK = int(os.environ.get('ETICK', '25'))
EFF = dict(LAM=0.94, CS=5.0, CE=0.3)


class HandEffort:
    def __init__(self, g=None, etick=ETICK, noise=0.0, rng=None):
        self.g = {**EFF, **(g or {})}; self.E = 0.0; self.y = 0.0; self.n = 0; self.vs = 0.0; self.k = etick; self.hist = []
        self.noise = noise; self.rng = rng or np.random.default_rng(0); self.gain = 1.0 - (0.15 * self.rng.random() if noise else 0.0)
    def low(self, u):
        L = self.g['LAM']; self.y = float(np.clip(L * self.y + (1 - L) * u, -.5, .5))
        return self.gain * self.y + (self.noise * float(self.rng.standard_normal()) if self.noise else 0.0)   # 'noisy': a stand-in for the cell's error
    def update(self, e, slope=0.0):
        self.E = self.low(float(np.clip(self.g['CS'] * slope + self.g['CE'] * e, -.5, .5))); return self.E
    def __call__(self, s, cmd):
        self.vs += s['comv']; self.n += 1
        if self.n % self.k == 0:
            e = cmd - self.vs / self.k; self.vs = 0.0; self.update(e, s.get('slope', 0.0)); self.hist.append(self.E)
        return self.E


def make(kind, g=None, part=None, m=1.0, rng=None):
    if kind == 'hand': return HandEffort(g)
    if kind == 'noisy': return HandEffort(g, noise=float(os.environ.get('ENOISE', '0.03')), rng=rng)
    import effort_cell as EC
    return (EC.LoopEffort if kind == 'loop' else EC.PartEffort)(g, part, m, rng)
