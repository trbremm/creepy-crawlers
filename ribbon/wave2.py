"""Ribbon wave task (wave.py) with (a) several numbers per point and (b) a bent torus (owner, 2026-12-06 23:36: "Yes. Or a torus",
answering: is the wave failure the volume idea or my choice of one number per point?).

How links are decided (standing rule): still NO LINKS. Each point now holds D numbers. What point j sends to point i is
    sum_k band_k(d_ij) * B_k h_j   (+ AXIS * sum_k band_k(d_ij) * dz/d * G_k h_j)
band_k are the same 4 distance bands as ribbon.py (centres 0, .4, .8, 1.2, cut beyond 1.6); B_k, G_k are D x D matrices shared by
the whole volume. So the strength between two points is a function of their separation only; it is just a small matrix (how
each of j's numbers feeds each of i's) instead of one number. D=1 gives back ribbon.py's volume exactly. Per point (shared by its
copies in every slice): learned position, bias (D), input gains (D x 2), answer weights (D). Update:
    h_i <- (1-a) h_i + a tanh(A h_i + heard_i + drive_i)       A: D x D, shared.
GEO: cyl_loop (the axis closes on itself, distance along it measured round the loop: as LOOP=1 before), cyl_open (as LOOP=0),
     torus (the slices bent round a ring of centre-line length T: major radius T / 2pi, the cylinder's cross-section radius 1;
            plain straight-line distance in space. A short ring is strongly bent: at 16 slices the inner side is 1.55 from the
            ring's centre and the outer side 3.55, so inner points are packed tighter. At 128 slices it is nearly straight.
            Topologically the looping cylinder was already a solid torus; this one is also bent.)

  GEO=torus D=4 AXIS=0 SEED=1 python wave2.py   -> results/wave2_torus_D4_A0_s1.json
"""
import os, sys, json, time, math
import numpy as np, torch, warnings
warnings.filterwarnings('ignore'); torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
E = lambda k, d: type(d)(os.environ.get(k, d))
GEO, D, AXIS, SEED = os.environ.get('GEO', 'cyl_loop'), E('D', 4), E('AXIS', 0), E('SEED', 1)
K, REACH, ALPHA, NOISE, STEPS, BATCH, LR = 16, 1.6, 0.5, 0.05, E('STEPS', 4000), 64, E('LR', 0.01)
V, TTRAIN = 6, 16
LAM = torch.tensor([8.0, 4.0, 2.0]); CENTRES = torch.tensor([0.0, 0.4, 0.8, 1.2]); BW = 0.3
BINS = [(1, 4), (5, 10), (11, 26), (27, 58), (59, 122)]
TAG = os.environ.get('TAG', ''); NAME = f'wave2_{GEO}_D{D}_A{AXIS}_s{SEED}{TAG}'
LOOP = GEO != 'cyl_open'

class Vol(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); u = torch.rand(K, 3, generator=g)
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95); self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1]); z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        s = 0.3 / math.sqrt(D)
        self.B = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g) * AXIS)
        self.A = torch.nn.Parameter(s * torch.randn(D, D, generator=g))
        self.bias = torch.nn.Parameter(0.1 * torch.randn(K, D, generator=g)); self.gin = torch.nn.Parameter(0.5 * torch.randn(K, D, 2, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(K, D, generator=g) / math.sqrt(D)); self.c = torch.nn.Parameter(torch.zeros(1))

    def coords(self, T):
        """3-D positions and the coordinate along the axis (in slices) of all T*K points"""
        r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]
        s = (t + z).reshape(-1); a = r * torch.cos(self.th); b = r * torch.sin(self.th); a, b = a.repeat(T), b.repeat(T)
        if GEO == 'torus':
            Rm = T / (2 * math.pi); phi = 2 * math.pi * s / T
            p = torch.stack([(Rm + a) * torch.cos(phi), (Rm + a) * torch.sin(phi), b], -1)
        else:
            p = torch.stack([a, b, s], -1)
        return p, s

    def bands(self, T):
        """pairs (I, J) within reach and their band values (E, 4) and signed axis factor (E,)"""
        p, s = self.coords(T); N = T * K
        si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = si[:, None] + off[None]
        keep = torch.ones_like(sj, dtype=torch.bool) if LOOP else (sj >= 0) & (sj < T); sj = sj % T
        I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K)
        m = keep[:, :, None].expand(N, 5, K); u = torch.unique(I[m] * N + J[m]); I, J = u // N, u % N
        m = I != J; I, J = I[m], J[m]
        dv = p[J] - p[I]; dz = s[J] - s[I]
        if LOOP: dz = dz - T * torch.round(dz / T)
        if GEO != 'torus': dv = torch.cat([dv[:, :2], dz[:, None]], 1)
        d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2
        bd = win[:, None] * torch.exp(-((d[:, None] - CENTRES) / BW) ** 2)
        return I, J, bd, dz / d, N

    def run(self, a, ph, T, steps, noise=0.0):
        Bn = len(a); I, J, bd, ax, N = self.bands(T); dense = T <= 24
        mats = [(bd[:, k], self.B[k]) for k in range(4)] + ([(bd[:, k] * ax, self.G[k]) for k in range(4)] if AXIS else [])
        if dense:
            Ws = []
            for w, M in mats: W = torch.zeros(N, N); W = W.index_put((I, J), w); Ws.append((W, M))
        else:
            Ws = [(torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce(), M) for w, M in mats]
        p, s = self.coords(T); sdet = s.detach()
        target = (a[:, None, :] * torch.sin(2 * math.pi * sdet[None, :, None] / LAM + ph[:, None, :])).sum(-1)   # (B,N)
        shown = (torch.arange(N) // K < V).float()
        gin = self.gin.repeat(T, 1, 1)                                       # (N,D,2)
        drive = (gin[None, :, :, 0] * (target * shown)[..., None] + gin[None, :, :, 1] * shown[None, :, None]) + self.bias.repeat(T, 1)
        h = torch.zeros(Bn, N, D); outs = {}; ro = self.ro.repeat(T, 1)
        for st in range(1, max(steps) + 1):
            heard = 0
            for W, M in Ws:
                hm = h @ M.T                                                  # (B,N,D)
                if dense: heard = heard + torch.einsum('ij,bjd->bid', W, hm)
                else: heard = heard + torch.sparse.mm(W, hm.permute(1, 0, 2).reshape(N, Bn * D)).reshape(N, Bn, D).permute(1, 0, 2)
            h = (1 - ALPHA) * h + ALPHA * torch.tanh(h @ self.A.T + heard + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if st in steps: outs[st] = (h * ro).sum(-1) + self.c
        return [outs[st] for st in steps], target, shown

def patterns(g, B):
    return torch.randn(B, 3, generator=g) / math.sqrt(3), 2 * math.pi * torch.rand(B, 3, generator=g)

@torch.no_grad()
def evaluate(net, g, B=100):
    res = {}
    for T in (16, 32, 64, 128):
        H = T - V; S = 3 * H; a, ph = patterns(g, B)
        (o1, o2), y, shown = net.run(a, ph, T, [S, S + 20])
        dist = torch.arange(T * K) // K - V + 1; hid = shown == 0; var = (y ** 2).mean(); r = {}
        for nm, o in (('S', o1), ('S+20', o2)):
            e = (o - y) ** 2; rr = dict(all=float(1 - e[:, hid].mean() / var))
            for lo, hi in BINS:
                m = hid & (dist >= lo) & (dist <= hi)
                if m.any(): rr[f'{lo}-{hi}'] = float(1 - e[:, m].mean() / var)
            r[nm] = rr
        r['moving'] = float(((o1 - o2) ** 2).mean() / var); res[T] = r
    return res

if __name__ == '__main__':
    torch.manual_seed(SEED); g = torch.Generator().manual_seed(SEED + 100)
    net = Vol(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR); H = TTRAIN - V; hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        a, ph = patterns(g, BATCH); S = int(torch.randint(2 * H, 3 * H + 1, (1,), generator=g))
        (o1, o2), y, shown = net.run(a, ph, TTRAIN, [S, S + 8], noise=NOISE); hid = shown == 0
        loss = sum(((o - y.detach()) ** 2)[:, hid].mean() for o in (o1, o2)) / 2 / (y ** 2).mean().detach()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, loss=loss.item())); print(f'{NAME} step {step} kept {1 - loss.item():.3f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, torch.Generator().manual_seed(999))
    for T, r in ev.items():
        print(f'{NAME} test {T} slices: kept ' + ' '.join(f'{k} {v:.2f}' for k, v in r['S'].items()) + f' | +20: {r["S+20"]["all"]:.2f} | moving {r["moving"]:.3f}', flush=True)
    json.dump(dict(name=NAME, geo=GEO, D=D, axis=AXIS, seed=SEED, steps=STEPS, hist=hist, test=ev, params=sum(p.numel() for p in net.parameters()),
                   state={k: v.tolist() for k, v in net.state_dict().items()}, minutes=(time.time() - t0) / 60),
              open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
