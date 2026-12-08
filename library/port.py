"""The standard port of the part library (LOG 2026-12-08 10:34; field port of LOG 10:05 / 10:19, ribbon/fieldport.py).

A slice is a ring of K = 16 points with places (r, th, z). Every slice has an ARROW m = (2/K) sum_k h_k (cos th_k, sin th_k), read from the
points' places with no trained read-out. A FIELD SLICE has K points at even angles (r 0.6, z 0.5) whose state is set each tick:
h_k = m_x cos th_k + m_y sin th_k. A join copies the arrow a source slice had one tick earlier into a field slice; a sensor writes its value.
Operations on a join (geometry): 'half' turns the field slice 180 degrees (m -> -m), 'mirror' reflects it (m_x -> -m_x).

A STRIP is a row of slices (part slices and field slices), open or closed into a ring. Links come from distances as in ribbon/board.py,
wave2.py and fieldport.py (listener's curves B, G, the axis term, self term A, leak ALPHA, reach 1.6, slices up to 2 apart).
A part is a dict of tensors: r, th, z [K], B, G [4], A [], base [K] (the constant drive). This file is the only hand-written piece."""
import os, sys, math, torch
HERE = os.path.dirname(os.path.abspath(__file__)); RIB = os.path.join(HERE, '..', 'ribbon')
if RIB not in sys.path: sys.path.insert(0, RIB)
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_open'
import wave2 as W2
K, REACH, ALPHA, CENTRES, BW, NOISE = W2.K, W2.REACH, W2.ALPHA, W2.CENTRES, W2.BW, W2.NOISE
FTH = 2 * math.pi * torch.arange(K) / K
FIELD = dict(r=torch.full((K,), 0.6), th=FTH, z=torch.full((K,), 0.5))
FW = torch.stack([torch.cos(FTH), torch.sin(FTH)], 1)                         # field write-out by place [K, 2]


def turn(m, op):
    """op: None, 'half', 'mirror', or a control arrow u [..., 2]: the TWIST join, the field slice turned by the angle of u (owner 12-08:
    "We used topology to help with addition"). On a dip-code arrow (a, 0) turned by the angle phi of a unit control arrow, x = a cos phi:
    a product made by a turn. A half turn is the twist by pi; a seam is a fixed twist."""
    if torch.is_tensor(op):
        ph = torch.atan2(op[..., 1], op[..., 0]); c, s = torch.cos(ph), torch.sin(ph)
        return torch.stack([c * m[..., 0] - s * m[..., 1], s * m[..., 0] + c * m[..., 1]], -1)
    if op in (None, 'none'): return m
    if op == 'half': return -m
    if op == 'mirror': return torch.stack([-m[..., 0], m[..., 1]], -1)
    raise ValueError(op)


_PC = {}


def _pairs(S, loop):
    if (S, loop) in _PC: return _PC[(S, loop)]
    sl = torch.arange(S * K) // K; I, J = [], []
    for off in (-2, -1, 0, 1, 2):
        if loop and S < 5 and off in (-2, 2): continue
        sj = sl + off; ok = torch.ones_like(sj, dtype=torch.bool) if loop else (sj >= 0) & (sj < S); sj = sj % S
        for k in range(K):
            j = sj * K + k; m = ok & (j != torch.arange(S * K)); I.append(torch.arange(S * K)[m]); J.append(j[m])
    I, J = torch.cat(I), torch.cat(J); u = torch.unique(I * (S * K) + J); _PC[(S, loop)] = (u // (S * K), u % (S * K)); return _PC[(S, loop)]


class Strip:
    """slots: list of part dicts or None (None = field slice). Differentiable in the parts' tensors. step(h, fields) with fields
    [B, nfield, 2] in the order of the field slices; returns (new h, arrows [B, S, 2])."""
    def __init__(self, slots, loop=False):
        self.slots, self.S, self.loop = slots, len(slots), loop; S = self.S; N = S * K
        self.isf = torch.tensor([p is None for p in slots]); self.fidx = [i for i, p in enumerate(slots) if p is None]
        parts = [p for p in slots if p is not None]; self.parts = parts; idmap = {}; own = []
        for p in slots:
            if p is None: own.append(-1)
            else:
                if id(p) not in idmap: idmap[id(p)] = len(idmap)
                own.append(idmap[id(p)])
        self.uparts = [None] * len(idmap)
        for p in slots:
            if p is not None: self.uparts[idmap[id(p)]] = p
        self.own = torch.tensor(own); self.build()

    def build(self):
        S, N = self.S, self.S * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K; o = self.own[sl]; fpt = o < 0; oc = o.clamp(min=0)
        st = lambda key: torch.stack([p[key] for p in self.uparts])
        r = torch.where(fpt, FIELD['r'][pt], st('r')[oc, pt]); th = torch.where(fpt, FIELD['th'][pt], st('th')[oc, pt]); z = torch.where(fpt, FIELD['z'][pt], st('z')[oc, pt])
        s = sl.float() + z; I, J = _pairs(S, self.loop); dz = s[J] - s[I]
        if self.loop: dz = torch.remainder(dz + S / 2, S) - S / 2
        dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
        d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - CENTRES) / BW) ** 2)
        w = (bd * st('B')[oc[I]]).sum(1) + (bd * st('G')[oc[I]]).sum(1) * dz / d
        self.W = torch.zeros(N, N).index_put((I, J), w, accumulate=True)
        self.base = torch.where(fpt, torch.zeros(N), st('base')[oc, pt]); self.A = torch.where(fpt, torch.zeros(N), st('A')[oc])
        self.fpt = fpt; self.rd = torch.stack([torch.cos(th), torch.sin(th)], 1) * (2.0 / K)            # arrow read-out by place [N, 2]
        fw = torch.zeros(N, len(self.fidx), 2)
        for j, i in enumerate(self.fidx): fw[i * K:(i + 1) * K, j] = FW
        self.fw = fw

    def zeros(self, B): return torch.zeros(B, self.S * K)

    def step(self, h, fields=None, noise=0.0):
        hn = (1 - ALPHA) * h + ALPHA * torch.tanh(self.A * h + h @ self.W.T + self.base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        if self.fidx:
            fset = torch.einsum('bfc,nfc->bn', fields, self.fw) if fields is not None else torch.zeros_like(hn)
            hn = torch.where(self.fpt[None], fset, hn)
        return hn, self.arrows(hn)

    def arrows(self, h): return (h[:, :, None] * self.rd[None]).reshape(h.shape[0], self.S, K, 2).sum(2)
