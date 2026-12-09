"""The biped's brain as a board of arrow adders (shelf part sum_avg_s*, fly/sumcell.py), the fruit fly's recipe on legs (log 2026-12-09).

Every control law here is a SUM of two terms, so each is one component of an arrow adder: a = the "where" term (a gain times an error),
b = the "how fast" term (a gain times a rate, through a half-turn seam: -b). An adder adds two whole 2-D arrows, so two independent sums
share one adder (x and y). Each adder answers one tick late (the port lag), so chained sums pay one tick per link.

Backends (ADDER=...):  hand   a + b at once (the board's laws with no lag: the design ceiling)
                       exact  a + b one tick late (the same timing as parts: losses split into board design and part precision)
                       part   the shelf arrow adder sum_avg_s<seed>, at density m with jitter (library/density.py DenseStrip, averaged links)
Inputs are scaled by IN (so arrows stay inside the adder's schooled range |a|, |b| <= 0.5) and outputs scaled back by 1/IN.

Muscles (hand physics, as the fly's wing hinge): torque command -> actuator (gear 100 N m).
The gait's state machine (which leg is stance, when to switch) is a HAND RULE, scaffolding for a later school."""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
IN = float(os.environ.get('IN', '0.25'))           # input scale into the adders: a torque command of 1 (100 N m) is an arrow of IN


class HandAdders:
    lag = 0
    def __init__(self, n): self.out = np.zeros((n, 2))
    def step(self, a, b): self.out = np.asarray(a) + np.asarray(b); return self.out


class ExactAdders:
    """a + b one tick late; noise > 0 adds Gaussian error to every output (a stand-in for a part's imprecision while schooling gains)"""
    lag = 1
    def __init__(self, n, noise=0.0, rng=None): self.out = np.zeros((n, 2)); self.noise = noise; self.rng = rng or np.random.default_rng(0)
    def step(self, a, b):
        o = self.out.copy(); self.out = np.asarray(a) + np.asarray(b)
        if self.noise: self.out = self.out + self.noise * self.rng.standard_normal(self.out.shape)
        return o


class PartAdders:
    """n copies of one shelf adder (each its own density draw), batched into one block-diagonal strip per copy"""
    lag = 1
    def __init__(self, part, n, m=1.0, rng=None):
        import torch, density as DN
        DN.KEEP_HEAR = False; self.torch = torch; torch.set_num_threads(int(os.environ.get('THREADS', '1')))
        rng = rng or np.random.default_rng(0); import fieldpart as FPT
        if isinstance(part, FPT.FieldPart): self.st = [FPT.CloudStrip([None, part, None], m, rng) for _ in range(n)]   # field part (library/fieldpart.py): sampled afresh at any density
        else: self.st = [DN.DenseStrip([None, part, None], m, True, rng) for _ in range(n)]
        # one big block-diagonal strip: stack every copy's matrices so a tick is one matmul
        Ns = [s.N for s in self.st]; N = sum(Ns); off = np.cumsum([0] + Ns)
        W = torch.zeros(N, N); self.base = torch.cat([s.base for s in self.st]); self.A = torch.cat([s.A for s in self.st])
        self.isf = torch.cat([s.isf for s in self.st]); fw = torch.zeros(N, 2 * n, 2); rd = torch.zeros(n, N, 2)
        for i, s in enumerate(self.st):
            W[off[i]:off[i + 1], off[i]:off[i + 1]] = s.W
            fw[off[i]:off[i + 1], 2 * i:2 * i + 2] = s.fw
            sel = (s.sl == 1); idx = torch.arange(off[i], off[i + 1])[sel]; rd[i, idx] = s.rd[sel]
        self.W, self.fw, self.rd = W, fw, rd; self.h = torch.zeros(1, N); self.n = n; self.out = np.zeros((n, 2))
        import port as PT; self.alpha = PT.ALPHA

    def step(self, a, b):
        t = self.torch
        with t.no_grad():
            f = t.tensor(np.stack([a, b], 1).reshape(1, 2 * self.n, 2), dtype=t.float32)
            h = self.h; drive = h @ self.W.T
            hn = (1 - self.alpha) * h + self.alpha * t.tanh(self.A * h + drive + self.base)
            fset = t.einsum('bfc,nfc->bn', f, self.fw); self.h = t.where(self.isf[None], fset, hn)
            self.out = t.einsum('bn,knc->bkc', self.h, self.rd)[0].numpy().astype(float)
        return self.out


def make_adders(kind, n, seed=1, m=1.0, rng=None):
    if kind == 'hand': return HandAdders(n)
    if kind == 'exact': return ExactAdders(n)
    if kind == 'noisy': return ExactAdders(n, float(os.environ.get('ANOISE', '0.02')), rng)
    import lib
    name = os.environ.get('SUMPART', 'sum_avg_s{seed}').format(seed=seed)   # SUMPART=fsum_L1H3_s{seed}: field adders (log 2026-12-09 integration)
    if lib.meta(name).get('field'):
        import fieldpart as FPT; return PartAdders(FPT.load(name), n, m, rng)
    return PartAdders(lib.load(name), n, m, rng)
