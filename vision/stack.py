"""Column stack with density-averaged links (vision/PLAN.md revision 2; owner rule 2026-12-08: "averaging should be a rule", CLAUDE.md).
L layers, each a ring of N columns at the SAME angular spacing (layer k at radius offset RHO * k), one part per layer shared by its columns
(bug/leg.Part tensors: places r, th, z; listener curves B, G; self term A; bias; input gains gin; read-out ro, c). Links from distance only,
as bug/vol.py and strat.py, but at DENSITY m: every point is replaced by m jittered copies (m >= 1) or a random share m is kept (m < 1),
jitter SIGMA, and every link is divided by m (a mean over neighbours, not a sum). At m = 1 with no jitter it is exactly the summed rule.
A column's read-out is the mean over its points times K (= the trained sum at m = 1).
Ports between layers (PORT=1): layer k > 0 gets, as its input channel 0, the read-out of the same column in layer k - 1 one tick earlier
(the relay that keeps the map, column by column). Layer 0 gets the brightness. Layers with port=False get no input (they only hear).
Differentiable in the parts' tensors."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eye as E
W2, K = E.W2, E.K
RHO, SIGMA = float(os.environ.get('RHO', '0.7')), float(os.environ.get('SIGMA', '0.05'))
MREACH = float(os.environ.get('MREACH', '0'))   # 0 = the shared link reach W2.REACH (1.6) everywhere
MS_TRAIN = [0.5, 1.0, 2.0]; MS_TEST = [0.5, 1.0, 2.0, 3.0]


class Stack:
    def __init__(self, Ps, N, m=1.0, rng=None, ports=None, jitter=None, mirror=None):
        """Ps: one param dict per layer; ports[k]: layer k hears layer k-1's read-out as input (k > 0);
        mirror[k]: layer k is laid out as the mirror image of its part (point offsets along the ring and the directional curve G negated: the chiasm crossing)."""
        rng = rng or np.random.default_rng(0); L = len(Ps); self.N, self.L, self.m = N, L, m
        self.ports = ports or [False] * L; mir = mirror or [False] * L; jit = (m != 1) if jitter is None else jitter
        X, Y, Sx, LAY, COL, PT = [], [], [], [], [], []
        for k, p in enumerate(Ps):
            for i in range(N):
                idx = np.repeat(np.arange(K), int(round(m))) if m >= 1 else np.sort(rng.choice(K, max(1, int(round(m * K))), replace=False))
                j = torch.tensor(SIGMA * rng.standard_normal((len(idx), 3)) if jit else np.zeros((len(idx), 3)), dtype=torch.float32); idx = torch.tensor(idx)
                r = p['r'][idx] + RHO * k; th = p['th'][idx]
                X.append(r * torch.cos(th) + j[:, 0]); Y.append(r * torch.sin(th) + j[:, 1]); Sx.append(i + (-1 if mir[k] else 1) * p['z'][idx] + j[:, 2])
                LAY.append(torch.full((len(idx),), k)); COL.append(torch.full((len(idx),), i)); PT.append(idx)
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Sx); self.lay, self.col, self.pt = torch.cat(LAY), torch.cat(COL), torch.cat(PT); n = len(x); self.n = n
        dz = s[None, :] - s[:, None]; dz = dz - N * torch.round(dz / N)
        d = torch.sqrt((x[None] - x[:, None]) ** 2 + (y[None] - y[:, None]) ** 2 + dz ** 2 + 1e-9)
        reach = torch.full((n,), W2.REACH)
        if MREACH > 0: reach[self.lay >= 1] = MREACH   # rung 5c: a short-reach medulla (listeners in layers >= 1 hear only this close)
        win = torch.clamp(1 - (d / reach[:, None]) ** 2, min=0) ** 2 * (1 - torch.eye(n)); bd = win[..., None] * torch.exp(-((d[..., None] - W2.CENTRES) / W2.BW) ** 2)
        st = lambda key: torch.stack([p[key] for p in Ps])
        Bc, Gc = st('B')[self.lay], (st('G') * torch.tensor([-1.0 if v else 1.0 for v in mir])[:, None])[self.lay]   # a mirrored layer flips the directional curve too                                        # listener = row
        self.W = ((bd * Bc[:, None]).sum(-1) + (bd * Gc[:, None]).sum(-1) * dz / d) / m
        C = max(p['gin'].shape[1] for p in Ps); gin = torch.stack([torch.nn.functional.pad(p['gin'], (0, C - p['gin'].shape[1])) for p in Ps])
        self.gin = gin[self.lay, self.pt]; self.C = C
        self.ro = st('ro')[:, :, 0][self.lay, self.pt]; self.c = st('c')[:, 0]; self.bias = st('bias')[self.lay, self.pt]; self.A = st('A').reshape(-1)[self.lay]
        cnt = torch.zeros(L * N).index_add_(0, self.lay * N + self.col, torch.ones(n)); self.rw = K / cnt[self.lay * N + self.col]   # mean x K

    def readout(self, h):
        """h [B, n] -> per layer, per column read-outs [B, L, N]"""
        o = torch.zeros(h.shape[0], self.L * self.N).index_add_(1, self.lay * self.N + self.col, h * self.ro * self.rw)
        return o.reshape(-1, self.L, self.N) + self.c[None, :, None]

    def init(self, B):
        """fresh state for step(): (h [B, n], last read-outs [B, L, N])"""
        return torch.zeros(B, self.n), torch.zeros(B, self.L, self.N)

    def step(self, xt, state, noise=0.0):
        """one tick: xt [B, N, C0] layer-0 input; state from init() or the last step -> (read-outs [B, L, N], new state)"""
        h, prev = state; B = xt.shape[0]
        inp = torch.zeros(B, self.L, self.N, self.C); inp[:, 0, :, :xt.shape[-1]] = xt
        for k in range(1, self.L):
            if self.ports[k]: inp[:, k, :, 0] = prev[:, k - 1]
        drive = (inp[:, self.lay, self.col] * self.gin).sum(-1) + self.bias
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(self.A * h + h @ self.W.T + drive)
        if noise: h = h + noise * torch.randn_like(h)
        o = self.readout(h); return o, (h, o)

    def run(self, x, noise=0.0):
        """x [B, T, N, C0] inputs of layer 0 (brightness channels) -> read-outs [B, T, L, N]"""
        B, T = x.shape[:2]; h = torch.zeros(B, self.n); prev = torch.zeros(B, self.L, self.N); out = []
        for t in range(T):
            inp = torch.zeros(B, self.L, self.N, self.C); inp[:, 0, :, :x.shape[-1]] = x[:, t]
            for k in range(1, self.L):
                if self.ports[k]: inp[:, k, :, 0] = prev[:, k - 1]
            drive = (inp[:, self.lay, self.col] * self.gin).sum(-1) + self.bias
            h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(self.A * h + h @ self.W.T + drive)
            if noise: h = h + noise * torch.randn_like(h)
            prev = self.readout(h); out.append(prev)
        return torch.stack(out, 1)
