"""Step-by-step runner for ribbon parts (bug/). Same volume as ribbon/board.py and ribbon/gait.py: open chains (or rings) of slices,
16 points per slice, one number per point, positions learned, links from distance bands with the LISTENER's curves (B, G) and the axis term,
self term A, leak ALPHA. Generalised only in the number of input channels (gin [K, C]) and read-outs (ro [K, O], c [O]).

A Ribbon is a row of slices, each owned by one part (a params dict as board.params gives, or with more channels). It keeps its own state h
and moves one tick per step(x), x = [B, S, C] inputs per slice. Read-outs [B, S, O]. loop=True closes the row into a ring (slice S-1 is next
to slice 0; distances along the axis are taken round the ring). Parts in different Ribbons talk only through ports: one part's read-out is
given, unchanged, as another part's input on the next tick."""
import os, sys, math, torch
HERE = os.path.dirname(os.path.abspath(__file__)); RIB = os.path.join(HERE, '..', 'ribbon')
if RIB not in sys.path: sys.path.insert(0, RIB)
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_open'
import wave2 as W2
K = W2.K


def pairs(S, loop):
    sl = torch.arange(S * K) // K; I, J = [], []
    for off in (-2, -1, 0, 1, 2):
        sj = sl + off
        ok = torch.ones_like(sj, dtype=torch.bool) if loop else (sj >= 0) & (sj < S)
        sj = sj % S
        for k in range(K):
            j = sj * K + k; m = ok & (j != torch.arange(S * K)); I.append(torch.arange(S * K)[m]); J.append(j[m])
    I, J = torch.cat(I), torch.cat(J); u = torch.unique(I * (S * K) + J); return u // (S * K), u % (S * K)


def weights(Ps, owner, loop=False):
    S = len(owner); N = S * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K; o = torch.tensor(owner)[sl]
    st = lambda key: torch.stack([p[key] for p in Ps])
    r, th, z = st('r')[o, pt], st('th')[o, pt], st('z')[o, pt]; s = sl.float() + z; I, J = pairs(S, loop)
    dz = s[J] - s[I]
    if loop: dz = torch.remainder(dz + S / 2, S) - S / 2
    dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    w = (bd * st('B')[o[I]]).sum(1) + (bd * st('G')[o[I]]).sum(1) * dz / d
    return torch.zeros(N, N).index_put((I, J), w, accumulate=True)


class Ribbon:
    def __init__(self, Ps, owner, loop=False, B=1):
        self.Ps, self.owner, self.S = Ps, list(owner), len(owner); N = self.S * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K
        o = torch.tensor(owner)[sl]; self.W = weights(Ps, owner, loop)
        gin = [p['gin'] if p['gin'].dim() == 2 else p['gin'][:, None] for p in Ps]; C = max(g.shape[1] for g in gin)
        gin = torch.stack([torch.nn.functional.pad(g, (0, C - g.shape[1])) for g in gin]); self.gin = gin[o, pt]          # [N, C]
        ro = [p['ro'] if p['ro'].dim() == 2 else p['ro'][:, None] for p in Ps]; O = max(r.shape[1] for r in ro)
        ro = torch.stack([torch.nn.functional.pad(r, (0, O - r.shape[1])) for r in ro]); self.ro = ro[o, pt]               # [N, O]
        c = [p['c'].reshape(-1) for p in Ps]; c = torch.stack([torch.nn.functional.pad(x, (0, O - len(x))) for x in c]); self.c = c[torch.tensor(owner)]  # [S, O]
        self.bias = torch.stack([p['bias'] for p in Ps])[o, pt]; self.A = torch.stack([p['A'].reshape(()) for p in Ps])[o]
        self.C, self.O = C, O; self.reset(B)

    def reset(self, B=1, h=None): self.h = torch.zeros(B, self.S * K) if h is None else h

    def step(self, x, noise=0.0):
        """x [B, S, C] -> read-outs [B, S, O]"""
        drive = (x.repeat_interleave(K, 1) * self.gin).sum(-1) + self.bias
        self.h = (1 - W2.ALPHA) * self.h + W2.ALPHA * torch.tanh(self.A * self.h + self.h @ self.W.T + drive)
        if noise: self.h = self.h + noise * torch.randn_like(self.h)
        return torch.einsum('bsk,sko->bso', self.h.reshape(-1, self.S, K), self.ro.reshape(self.S, K, self.O)) + self.c[None]
