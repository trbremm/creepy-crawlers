"""Learned, density-averaged spreading for the touch skin (owner 2026-12-08, "yes" to: test a learned, averaged spreading in place of the
hand-written part). The drum skin (tentskin_drum.py) spreads the touch by a hand-written heat kernel and normalises it by the total pressed
length. Here both are learned, under the averaging rule (CLAUDE.md, finding 11): what a cell hears is divided by the cell density.

  local cell      as the drum skin: own 8 pressure points at the end of the press -> (q >= 0, side); f(0) subtracted.
  spreading       a ribbon of C = 4 numbers per skin cell, T = 30 ticks: h_i <- (1 - a) h_i + a tanh(A h_i + (S / S0) sum_j W(d_ij) h_j
  ribbon          + U src_i + b), src_i = (q_i, q_i side_i). W(d) (C x C) is a learned function of the distance in METRES (4 bumps, reach 6 cm);
                  the factor S / S0 divides the sum by the density (cells per metre), so a cell hears a mean over its neighbours, not a sum.
                  Read-out: field_x = v . h_i (shared), field_y = 0. Normalisation is not given: the tanh must learn it.
  school          each batch a different spacing, density 1/2x to 3x of 2.5 cm (S = 0.83 to 5 cm), cell places jittered by 5% of S.
  control         NORM=0: the same, with the links summed (no S / S0 factor), same mixed-density school.
Muscles, port and receivers as tentskin_drum.py (the ES fine-tuned plain-arrow bend cells).
  SEED=1 [NORM=0] python tentskin_avg.py train   -> runs/tskinavg{,_sum}_<s>.pt
  python tentskin_avg.py quality                  -> results/feel/tskinavg_quality.json (both arms)
  python tentskin_avg.py boards                   -> results/feel/tskinavg_boards.json
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('PRESS', '2')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentskin as K, tentskin_drum as D
import tentacle as tt, tenttouch as tc
import torch, torch.nn as nn
E = os.environ.get
OUT = K.OUT; W = K.W; S0 = 0.025; CH = 4; TICKS = 30; JIT = 0.05
REACH = float(E('REACH', '0.06')); CEN = torch.linspace(0, REACH, 4); BW = REACH / 4   # REACH=0.12 (v2, LOG 17:30): at 0.06 a 5 cm skin barely hears its neighbours
VT = E('VTAG', '')   # '_r12' for REACH=0.12
NORM = int(E('NORM', '1'))


def layout(S, rng=None):
    """cell centres for spacing S, jittered by JIT * S (rng None: regular)"""
    nc = int(round(tt.LENGTH / S)); s = tt.LENGTH / nc; zc = (np.arange(nc) + 0.5) * s
    if rng is not None: zc = np.sort(np.clip(zc + JIT * s * rng.standard_normal(nc), 0.001, tt.LENGTH - 0.001))
    return zc, s


def final_skin(zc, s, p, rng):
    """the last tick of tentskin.episode's touch, read by cells at zc (patch s each): (nc, 2 KT)"""
    zp = zc[:, None] + ((np.arange(K.KT) + 0.5) / K.KT - 0.5)[None] * s; r = K.radius(zp) + tc.HS; X = np.stack([r, -r], 1); Z = np.stack([zp, zp], 1)
    sh, side, zt = int(p['shape']), p['side'], p['zt']; zz = np.linspace(0, tt.LENGTH, 801); rr = K.radius(zz) + tc.HS; lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if tc.sdf(sh, p['size'], p['rot'], side * mid, zt, side * rr, zz).min() > 0: hi = mid
        else: lo = mid
    xx = side * hi - side * p['depth']; pen = np.maximum(0, -tc.sdf(sh, p['size'], p['rot'], xx, zt, X, Z))
    pen = np.maximum(0, pen + tc.NOISE * rng.standard_normal(pen.shape) * (pen > 0)); return np.log1p(1000 * pen).reshape(len(zc), 2 * K.KT).astype(np.float32)


class Avg(nn.Module):
    def __init__(self, norm=True):
        super().__init__(); self.norm = norm; self.loc = D.Local()
        self.Wb = nn.Parameter(0.3 * torch.randn(len(CEN), CH, CH)); self.A = nn.Parameter(torch.eye(CH) * 0.5); self.U = nn.Parameter(0.5 * torch.randn(CH, 2))
        self.b = nn.Parameter(torch.zeros(CH)); self.v = nn.Parameter(0.5 * torch.randn(CH)); self.a = 0.5

    def links(self, zc, s):
        z = torch.tensor(zc, dtype=torch.float32); d = (z[:, None] - z[None]).abs(); win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2; win.fill_diagonal_(0)
        bump = win[..., None] * torch.exp(-((d[..., None] - CEN) / BW) ** 2)            # (n, n, 4)
        Wm = torch.einsum('ijk,kab->iajb', bump, self.Wb)                                  # (n, C, n, C)
        if self.norm: Wm = Wm * (s / S0)
        n = len(zc); return Wm.reshape(n * CH, n * CH)

    def forward(self, x, zc, s):                     # x (B, n, 2KT) -> field (B, n, 2)
        q, sd = self.loc.qs(x); src = torch.stack([q, q * sd], -1); B, n = q.shape; L = self.links(zc, s); h = x.new_zeros(B, n, CH)
        drive0 = src @ self.U.T + self.b
        for _ in range(TICKS):
            hn = torch.tanh(h @ self.A.T + (h.reshape(B, -1) @ L.T).reshape(B, n, CH) + drive0); h = (1 - self.a) * h + self.a * hn
        fx = h @ self.v; return torch.stack([fx, torch.zeros_like(fx)], -1)


def sample(rng):
    p = K.sample(rng); return p


def train():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); rng = np.random.default_rng(seed * 31 + NORM); t0 = time.time()
    net = Avg(bool(NORM)); opt = torch.optim.Adam(net.parameters(), lr=3e-3); steps = int(E('STEPS', '1500')); hist = []
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for it in range(steps):
        dens = rng.uniform(0.5, 3.0); S = S0 / dens; zc, s = layout(S, rng); P = [sample(rng) for _ in range(16)]
        X = torch.from_numpy(np.stack([final_skin(zc, s, p, rng) for p in P])); Y = torch.from_numpy(np.stack([np.stack([p['side'] * np.exp(-0.5 * ((zc - p['zt']) / W) ** 2), 0 * zc], 1) for p in P]).astype(np.float32))
        loss = ((net(X, zc, s) - Y) ** 2).mean(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sch.step()
        if it % 100 == 0 or it == steps - 1: hist.append(dict(it=it, dens=round(dens, 2), loss=float(loss))); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
    tag = ('' if NORM else '_sum') + VT; torch.save(net.state_dict(), f'{HERE}/runs/tskinavg{tag}_{seed}.pt')
    json.dump(dict(seed=seed, norm=NORM, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/tskinavg{tag}_train_{seed}.json', 'w'), indent=1)


def load(seed, norm=True):
    net = Avg(norm); net.load_state_dict(torch.load(f'{HERE}/runs/tskinavg{"" if norm else "_sum"}{VT}_{seed}.pt', weights_only=True)); net.eval(); return net


@torch.no_grad()
def fields(net, zc, s, X): return np.concatenate([net(torch.from_numpy(np.stack(X[i:i + 50])), zc, s).numpy() for i in range(0, len(X), 50)])


QS = (0.0083, 0.0125, 0.025, 0.05, 0.08)


def _quality(args):
    g, norm, S, jit = args; torch.set_num_threads(1); net = load(g, norm); rng = np.random.default_rng(99_000 + int(S * 1e4) + jit); zc, s = layout(S, rng if jit else None)
    P = [sample(rng) for _ in range(200)]; X = [final_skin(zc, s, p, rng) for p in P]; Q = fields(net, zc, s, X)
    Y = np.stack([p['side'] * np.exp(-0.5 * ((zc - p['zt']) / W) ** 2) for p in P]); pk = np.abs(Q[..., 0]).argmax(1); far = np.abs(Y) < 0.05
    return f'{"avg" if norm else "sum"}{g}_S{S}{"_jit" if jit else ""}', dict(cells=len(zc), mse=float(((Q[..., 0] - Y) ** 2).mean()),
        within_10cm=float(np.mean([abs(zc[k] - p['zt']) <= 0.1 for k, p in zip(pk, P)])), side_right=float(np.mean([np.sign(Q[i, k, 0]) == p['side'] for i, (k, p) in enumerate(zip(pk, P))])),
        peak=float(np.abs(Q[np.arange(len(P)), pk, 0]).mean()), phantom=float(np.abs(Q[..., 0][far]).mean()))


def quality():
    from multiprocessing import Pool
    jobs = [(g, nm, S, j) for nm in (True, False) for g in (1, 2, 3) for S in QS for j in (0, 1)]
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_quality, jobs))
    for k, v in res.items(): print(k, json.dumps({a: round(x, 3) for a, x in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tskinavg_quality{VT}.json', 'w'), indent=1)


def skin_fields(n, g, ps, S, norm=True):
    rng = np.random.default_rng(g + 900); sl = tt.LENGTH / n; zc, s = layout(S); X = []
    for p in ps:
        q = dict(shape=p['shape'], size=p['size'], rot=p['rot'], zt=(p['seg'] + p['along']) * sl, side=p['side'], depth=rng.uniform(0.004, 0.025)); X.append(final_skin(zc, s, q, rng))
    Q = fields(load(g, norm), zc, s, X); zk = (np.arange(n) + 0.5) * sl
    return np.stack([np.stack([np.interp(zk, zc, q[:, 0]), np.interp(zk, zc, q[:, 1])], 1) for q in Q]).astype(np.float32)


def _board(args):
    n, b, conds = args
    import tentcomb as C, tentfeel as F, tentport as T, tentfield as TF
    C.set_n(n); torch.set_num_threads(1); net = TF.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}_es_2_best.pt', weights_only=True))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); out = {}
    for c in conds:
        parts = c.split('_'); arm = parts[0][:3]; g = int(parts[0][3:]); S = float(parts[1][1:]); Q = skin_fields(n, g, ps, S, arm == 'avg')
        out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i])))
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    jobs = []
    for n in (16, 24):
        for b in (1, 2, 3):
            cs = [f'avg{g}_S{S}' for g in (1, 2, 3) for S in (0.0125, 0.025, 0.05, 0.08)] + [f'sum{g}_S{S}' for g in (1, 2, 3) for S in (0.0125, 0.05)]
            for i in range(0, len(cs), 3): jobs.append((n, b, cs[i:i + 3]))
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tskinavg_boards{VT}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'train': train, 'quality': quality, 'boards': boards}[sys.argv[1]]()
