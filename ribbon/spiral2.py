"""Two spirals joined END TO END (owner, 2026-12-06 23:37: "I wanted the spirals connected end to end").

Reading: one closed path inside the cylinder. Strand A climbs from the bottom to the top turning one way (right-handed); at the
top it runs straight on into strand B, which comes back down turning the other way (left-handed) and arrives where A started.
Joins and contacts are by nearness only: the two ends meet because the points are close there, and wherever A and B pass each
other on the way (crossings) their points hear each other too. THERE ARE NO LINKS: what j sends to i is a sum of distance bands
times shared D x D matrices (as wave2.py), plus the axis term (separation along the cylinder's axis) if AXIS=1. Positions are
fixed by the shape; per strand (not per point): bias, input gains, answer weights.

Task: wave.py's three waves (wavelength 8, 4, 2) laid ALONG THE PATH (path coordinate s = height on A, 2 Lz - height on B; one
unit of s = one unit of height). The first 6 units of path (bottom of A) are shown; every other point answers the value at its
own place on the path. Train path 16 (cylinder height 8), test 32, 64, 128.
PITCH (turns per unit height): same A 1/4, B 1/4 | moire A 1/4, B 3/8 (crossing angle drifts; whole turns so the ends meet).
ENDS: closed (the path is a ring) | open (B stops 2 units above the bottom: the path's ends are apart, control). 8
points per unit height per strand.
Radius 1 (the cylinder's own) and reach 0.6 (bands scaled down): along a strand a point hears about 2-3 points each side
(spacing 0.23); the two strands touch only near where they cross. (With radius 0.6 and reach 1.6 the strands were in contact
all along, a ladder rather than a path; checked before any run.)
  PITCH=moire ENDS=closed D=4 SEED=1 python spiral2.py   -> results/spiral2_moire_closed_D4_A0_s1.json
"""
import os, sys, json, time, math
import numpy as np, torch, warnings
warnings.filterwarnings('ignore'); torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
E = lambda k, d: type(d)(os.environ.get(k, d))
PITCH, ENDS, D, AXIS, SEED = os.environ.get('PITCH', 'moire'), os.environ.get('ENDS', 'closed'), E('D', 4), E('AXIS', 0), E('SEED', 1)
TURNS = dict(same=(0.25, 0.25), moire=(0.25, 0.375))[PITCH]
M, RAD, REACH, ALPHA, NOISE, STEPS, BATCH, LR, V = 8, 1.0, 0.6, 0.5, 0.05, E('STEPS', 4000), 64, E('LR', 0.01), 6
LAM = torch.tensor([8.0, 4.0, 2.0]); CENTRES = torch.tensor([0.0, 0.15, 0.3, 0.45]); BW = 0.12   # the ribbon's bands scaled to the shorter reach
BINS = [(1, 4), (5, 10), (11, 26), (27, 58), (59, 122)]
TAG = os.environ.get('TAG', ''); NAME = f'spiral2_{PITCH}_{ENDS}_D{D}_A{AXIS}_s{SEED}{TAG}'

def path(P):
    """points of a path of length P (cylinder height P/2): positions (N,3), path coordinate s (N,), strand (N,)"""
    Lz = P // 2; nA, nB = TURNS; zA = (torch.arange(M * Lz) + 0.5) / M
    thA = 2 * math.pi * nA * zA
    zB = Lz - (torch.arange(M * Lz) + 0.5) / M; thB = 2 * math.pi * nA * Lz + 2 * math.pi * nB * (Lz - zB)
    if ENDS == 'open': keep = zB > 2.0; zB, thB = zB[keep], thB[keep]
    pos = torch.cat([torch.stack([RAD * torch.cos(thA), RAD * torch.sin(thA), zA], 1), torch.stack([RAD * torch.cos(thB), RAD * torch.sin(thB), zB], 1)])
    s = torch.cat([zA, 2 * Lz - zB]); strand = torch.cat([torch.zeros(len(zA), dtype=torch.long), torch.ones(len(zB), dtype=torch.long)])
    return pos, s, strand

class Vol(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); s = 0.3 / math.sqrt(D)
        self.B = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, D, D, generator=g) * AXIS)
        self.A = torch.nn.Parameter(s * torch.randn(D, D, generator=g))
        self.bias = torch.nn.Parameter(0.1 * torch.randn(2, D, generator=g)); self.gin = torch.nn.Parameter(0.5 * torch.randn(2, D, 2, generator=g))
        self.ro = torch.nn.Parameter(0.5 * torch.randn(2, D, generator=g) / math.sqrt(D)); self.c = torch.nn.Parameter(torch.zeros(1))

    def run(self, a, ph, P, steps, noise=0.0, record=None):
        pos, s, st = path(P); N = len(pos); Bn = len(a)
        dv = pos[None] - pos[:, None]; d = dv.norm(dim=-1); d.fill_diagonal_(9.0); I, J = torch.nonzero(d < REACH, as_tuple=True)
        dd = d[I, J]; win = (1 - (dd / REACH) ** 2) ** 2; bd = win[:, None] * torch.exp(-((dd[:, None] - CENTRES) / BW) ** 2); ax = dv[I, J, 2] / dd
        mats = [(bd[:, k], self.B[k]) for k in range(4)] + ([(bd[:, k] * ax, self.G[k]) for k in range(4)] if AXIS else [])
        sparse = N > 300
        Ws = [((torch.sparse_coo_tensor(torch.stack([I, J]), w, (N, N)).coalesce()) if sparse else torch.zeros(N, N).index_put((I, J), w), Mx) for w, Mx in mats]
        target = (a[:, None, :] * torch.sin(2 * math.pi * s[None, :, None] / LAM + ph[:, None, :])).sum(-1)
        shown = (s < V).float()
        drive = self.gin[st][None, :, :, 0] * (target * shown)[..., None] + self.gin[st][None, :, :, 1] * shown[None, :, None] + self.bias[st]
        h = torch.zeros(Bn, N, D); outs = {}; ro = self.ro[st]
        for t in range(1, max(steps) + 1):
            heard = 0
            for W, Mx in Ws:
                hm = h @ Mx.T
                heard = heard + (torch.sparse.mm(W, hm.permute(1, 0, 2).reshape(N, Bn * D)).reshape(N, Bn, D).permute(1, 0, 2) if sparse else torch.einsum('ij,bjd->bid', W, hm))
            h = (1 - ALPHA) * h + ALPHA * torch.tanh(h @ self.A.T + heard + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if record is not None: record.append(((h * ro).sum(-1) + self.c)[0].detach().clone())
            if t in steps: outs[t] = (h * ro).sum(-1) + self.c
        return [outs[t] for t in steps], target, shown, s

def patterns(g, B): return torch.randn(B, 3, generator=g) / math.sqrt(3), 2 * math.pi * torch.rand(B, 3, generator=g)

@torch.no_grad()
def evaluate(net, g, B=100):
    res = {}
    for P in (16, 32, 64, 128):
        H = P - V; S = 3 * H; a, ph = patterns(g, B)
        (o1, o2), y, shown, s = net.run(a, ph, P, [S, S + 20]); hid = shown == 0; var = (y ** 2).mean(); dist = torch.floor(s - V).long() + 1; r = {}
        for nm, o in (('S', o1), ('S+20', o2)):
            e = (o - y) ** 2; rr = dict(all=float(1 - e[:, hid].mean() / var))
            for lo, hi in BINS:
                m = hid & (dist >= lo) & (dist <= hi)
                if m.any(): rr[f'{lo}-{hi}'] = float(1 - e[:, m].mean() / var)
            # the last 4 units of path (on a closed path: right below the shown part)
            m = hid & (s >= s.max() - 4); rr['last4'] = float(1 - e[:, m].mean() / var); r[nm] = rr
        r['moving'] = float(((o1 - o2) ** 2).mean() / var); res[P] = r
    return res

if __name__ == '__main__':
    torch.manual_seed(SEED); g = torch.Generator().manual_seed(SEED + 100)
    net = Vol(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR); H = 16 - V; hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        a, ph = patterns(g, BATCH); S = int(torch.randint(2 * H, 3 * H + 1, (1,), generator=g))
        (o1, o2), y, shown, _ = net.run(a, ph, 16, [S, S + 8], noise=NOISE); hid = shown == 0
        loss = sum(((o - y) ** 2)[:, hid].mean() for o in (o1, o2)) / 2 / (y ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, loss=loss.item())); print(f'{NAME} step {step} kept {1 - loss.item():.3f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, torch.Generator().manual_seed(999))
    for P, r in ev.items():
        print(f'{NAME} test path {P}: kept ' + ' '.join(f'{k} {v:.2f}' for k, v in r['S'].items()) + f' | +20: {r["S+20"]["all"]:.2f} | moving {r["moving"]:.3f}', flush=True)
    json.dump(dict(name=NAME, pitch=PITCH, ends=ENDS, D=D, axis=AXIS, seed=SEED, steps=STEPS, hist=hist, test=ev,
                   state={k: v.tolist() for k, v in net.state_dict().items()}, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
