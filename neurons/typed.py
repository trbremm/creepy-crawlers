"""Typed points: neuron types for the volume primitive (thread "Add neuron types, starting with inhibition", 2026-12-09; neurons/PLAN.md).

Owner 12-09: types "don't need to replace everything but since our goal is designed emergent intelligence they can be great tools".
So untyped points stay the default, and a part may tag some of its points with a TYPE. Tags are fixed (part of the layout, like a slice's
place in a strip); the school learns the links, places and gains as before.

The base is the eye-style ring of vision/stack.Stack (one shared part per column, bug/leg.Part tensors, averaged links, density m with
jitter). With no typed points (KI = 0) TypedRing is exactly Stack for one layer. Tags in this file:

- SIGN: the last KI of the K points of the part are INHIBITORY. Their rate is non-negative (h = relu(tanh(u)) through the leak), and
  what they send is never excitatory (Dale's law): they are cut out of the ordinary kernel and act only through
    LOCAL:  w_IJ = -(bd(d_IJ) . softplus(Bi_raw)) / m      (listener-blind, a non-positive bump of distance; averaged like every link)
    POOL :  every point hears -softplus(gp_raw[k]) * mean of all inhibitory rates on the ring (a broad inhibitory net, like basket cells;
            a mean, so it is the same at any ring size N and any density m).
  IMODE = local | pool | both.
  Inhibitory points listen to RATES: they hear relu(h) of their senders (an E point at -1 is silent, not negative) and have no self term.
- TIME CONSTANT: inhibitory points leak at ALPHA * TAUI (TAUI < 1 = slow inhibition; 1 = same as the rest).
Read-out: excitatory points only (the inhibitory ones are internal), mean x K as in Stack.
"""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); VIS = os.path.join(HERE, '..', 'vision')
if VIS not in sys.path: sys.path.insert(0, VIS)
import eye as E
W2, K = E.W2, E.K
SIGMA = 0.05
POOLNORM = os.environ.get('POOLNORM', 'mean')
F = torch.nn.functional


class TypedPart(torch.nn.Module):
    """bug/leg.Part (via vision/eye.Part) plus the tensors the types need. Tags live in self.tags (saved in params())."""
    def __init__(self, seed, cin=1, ki=4, imode='pool', taui=1.0):
        super().__init__(); self.base = E.Part(seed, cin, 1); g = torch.Generator().manual_seed(seed + 5000)
        self.Bi_raw = torch.nn.Parameter(-1.0 + 0.3 * torch.randn(4, generator=g))     # local inhibitory kernel (softplus >= 0, sign set by type)
        self.gp_raw = torch.nn.Parameter(0.0 + 0.3 * torch.randn(K, generator=g))      # how strongly each point hears the pool
        self.tags = dict(ki=ki, imode=imode, taui=taui)

    def params(self, detach=False):
        p = self.base.params(detach); f = (lambda t: t.detach()) if detach else (lambda t: t)
        p.update(Bi_raw=f(self.Bi_raw), gp_raw=f(self.gp_raw), ki=torch.tensor(self.tags['ki']), taui=torch.tensor(float(self.tags['taui'])),
                 poolnorm=torch.tensor(0 if POOLNORM == 'mean' else 1),
                 imode=torch.tensor({'local': 0, 'pool': 1, 'both': 2}[self.tags['imode']]))
        return p


def tags_of(p):
    ki = int(p.get('ki', torch.tensor(0))); im = ['local', 'pool', 'both'][int(p.get('imode', torch.tensor(1)))]
    return ki, im, float(p.get('taui', torch.tensor(1.0)))


class TypedRing:
    """a ring of N columns, one shared (typed) part. step(x [B, N, C]) -> read-outs [B, N]. Differentiable in the part."""
    def __init__(self, p, N, m=1.0, rng=None, B=1, jitter=None):
        rng = rng or np.random.default_rng(0); self.N, self.m = N, m; jit = (m != 1) if jitter is None else jitter
        ki, self.imode, taui = tags_of(p); X, Y, Sx, COL, PT = [], [], [], [], []
        for i in range(N):
            idx = np.repeat(np.arange(K), int(round(m))) if m >= 1 else np.sort(rng.choice(K, max(1, int(round(m * K))), replace=False))
            if m < 1 and ki:                                   # keep at least one inhibitory point per column at low density
                if not (idx >= K - ki).any(): idx = np.sort(np.append(idx[1:], rng.integers(K - ki, K)))
            j = torch.tensor(SIGMA * rng.standard_normal((len(idx), 3)) if jit else np.zeros((len(idx), 3)), dtype=torch.float32); idx = torch.tensor(idx)
            r, th = p['r'][idx], p['th'][idx]
            X.append(r * torch.cos(th) + j[:, 0]); Y.append(r * torch.sin(th) + j[:, 1]); Sx.append(i + p['z'][idx] + j[:, 2])
            COL.append(torch.full((len(idx),), i)); PT.append(idx)
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Sx); self.col, self.pt = torch.cat(COL), torch.cat(PT); n = len(x); self.n = n
        self.inh = self.pt >= K - ki if ki else torch.zeros(n, dtype=torch.bool)
        dz = s[None, :] - s[:, None]; dz = dz - N * torch.round(dz / N)
        d = torch.sqrt((x[None] - x[:, None]) ** 2 + (y[None] - y[:, None]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2 * (1 - torch.eye(n)); bd = win[..., None] * torch.exp(-((d[..., None] - W2.CENTRES) / W2.BW) ** 2)
        Wx = ((bd * p['B']).sum(-1) + (bd * p['G']).sum(-1) * dz / d) / m          # listener = row (one part: one curve)
        if ki:
            Wx = Wx * (~self.inh)[None].float()                                      # inhibitory senders leave the ordinary kernel
            if self.imode in ('local', 'both'):
                Wi = -(bd * F.softplus(p['Bi_raw'])).sum(-1) / m
                Wx = Wx + Wi * self.inh[None].float()
            self.gp = -F.softplus(p['gp_raw'])[self.pt] if self.imode in ('pool', 'both') else None
        else: self.gp = None
        self.W = Wx
        self.gin = p['gin'][self.pt]; self.bias = p['bias'][self.pt]; self.A = p['A']; self.ro = p['ro'][:, 0][self.pt] * (~self.inh).float(); self.c = p['c'][0]
        cnt = torch.zeros(N).index_add_(0, self.col, (~self.inh).float()); self.rw = (K - ki) / cnt[self.col]   # mean over E points x (K - ki): the trained sum at m = 1
        ci = torch.zeros(N).index_add_(0, self.col, self.inh.float()); self.icw = self.inh.float() / ci[self.col].clamp(min=1)   # 1 / inhibitory points in the column
        self.alpha = torch.where(self.inh, torch.tensor(W2.ALPHA * taui), torch.tensor(W2.ALPHA))
        self.h = torch.zeros(B, n)
        self.poolnorm = (['mean', 'colsum'][int(p['poolnorm'])] if 'poolnorm' in p else POOLNORM)   # parts saved before the tag: env POOLNORM

    def reset(self, B): self.h = torch.zeros(B, self.n)

    def pool(self, h):
        POOLNORM = self.poolnorm
        """POOLNORM=mean: mean inhibitory rate over the ring (same at any N; one winner among N gives 1/N). colsum: the sum over columns of
        each column's mean inhibitory rate (density-safe, and counts how many options are lit, at any N)"""
        if not self.inh.any(): return torch.zeros(h.shape[0], 1)
        if POOLNORM == 'mean': return h[:, self.inh].mean(1, keepdim=True)
        return (h * self.icw).sum(1, keepdim=True)

    def readout(self, h): return torch.zeros(h.shape[0], self.N).index_add_(1, self.col, h * self.ro * self.rw) + self.c

    def step(self, x, noise=0.0):
        h = self.h; drive = (x[:, self.col] * self.gin).sum(-1) + self.bias
        if self.inh.any():                     # inhibitory listeners hear RATES (relu of their senders) and have no self term
            u = torch.where(self.inh, torch.relu(h) @ self.W.T, self.A * h + h @ self.W.T) + drive
        else: u = self.A * h + h @ self.W.T + drive
        if self.gp is not None: u = u + self.gp * self.pool(h)
        a = torch.tanh(u)
        if self.inh.any(): a = torch.where(self.inh, torch.relu(a), a)
        h = (1 - self.alpha) * h + self.alpha * a
        if noise: h = h + noise * torch.randn_like(h)
        if self.inh.any(): h = torch.where(self.inh, h.clamp(min=0), h)
        self.h = h; return self.readout(h)
