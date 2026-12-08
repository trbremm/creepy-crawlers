"""Pattern memory on the looping point-cloud ribbon, with seams (owner, 2026-12-07: "The memory topology retested maybe?" -> "Yes").
  MODE=<hold|travel> SEAMS=<none|one|coarse|ruler|random> SEED=1 python loopmem.py  -> results/loopmem_<mode>_<seams>_s<seed>.json

How links are decided (standing rule): NO LINKS. The volume is wave2.Vol (D = 4 numbers per point, axis term on): K = 16 points per slice,
copies of the same points in every slice, T = 16 slices closed into a loop. What one point hears from another depends only on their
separation, through 4 distance bands shared by the whole volume (plus the signed axis term). Training moves the points.
A seam is one join between two slices where the next slice is seen turned (half or quarter turn) or mirrored (twist.py, seam2.py),
so only distances across that join change. Seam sets (joins numbered by the slice just above them; join 0 is between slices 15 and 0):
  none   - plain loop;            one    - half turn at join 0 (as twistadd.py);
  coarse - half turns at joins 0 and 8 (spacing 8 = the coarse wavelength);
  ruler  - one seam kind per scale, like the ticks of a ruler: half turns at 0, 8 (spacing 8, coarse), mirrors at 4, 12 (with those:
           spacing 4, middle), quarter turns at 2, 6, 10, 14 (with those: spacing 2, fine);
  random - the same 8 seams (2 half, 2 mirror, 4 quarter) at 8 joins drawn once at random (seed 0): as many marks, not tuned to any scale.
Task (as walk/patmem.py, but the pattern lies along the loop): a field of three waves along the axis, wavelengths 8, 4 and 2 slices
(2, 4 and 8 whole waves round the loop), random phases, equal strength. Each point is shown its own value for 3 steps with a store
signal, then G steps with no input (trained G = 8..40), then 4 steps with a recall signal; the answer of each point is read on the last 2.
  hold   - the answer is the pattern where it was stored;
  travel - the answer is the pattern moved along the loop by V slices per step since storing (V = 0.5: a delay line; at G = 320 it has
           gone round the loop 10 times, through every seam 10 times).
Noise 0.05 on every number at every step, in training and in testing. Scores at G = 20, 80, 320: kept (1 - squared error / variance),
per scale the least-squares weight on the true (moved) wave, and per scale the wave's size in the answer whatever its place (`amp`:
1 = full size; shows a pattern that is kept but has slipped)."""
import os, sys, json, time, math
os.environ.setdefault('D', '4'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2
E = os.environ.get
K, D = W2.K, W2.D; T = int(E('T', '16')); OPEN = int(E('OPEN', '0'));  # OPEN=1: the loop cut at join 0 (open cylinder)
LAM = torch.tensor([8.0, 4.0, 2.0])
MODE, SEAMS, SEED, STEPS, V = E('MODE', 'hold'), E('SEAMS', 'none'), int(E('SEED', '1')), int(E('STEPS', '3000')), float(E('V', '0.5'))
NAME = f'loopmem_{MODE}_{SEAMS}_s{SEED}' + E('TAG', '')
GMIN = int(E('GMIN', '8'))          # shortest trained gap
ROT = dict(half=math.pi, quarter=math.pi / 2)


def seam_set(name):
    if name == 'random':
        r = np.random.default_rng(0); js = sorted(r.choice(T, 8, replace=False).tolist()); kinds = ['half'] * 2 + ['mirror'] * 2 + ['quarter'] * 4; r.shuffle(kinds)
        return dict(zip(js, kinds))
    return dict(none={}, one={0: 'half'}, coarse={0: 'half', 8: 'half'},
                ruler={0: 'half', 8: 'half', 4: 'mirror', 12: 'mirror', 2: 'quarter', 6: 'quarter', 10: 'quarter', 14: 'quarter'})[name]


SEAMSET = seam_set(SEAMS)


def bands(net, seams=None):
    """pairs within reach, as twist.bands, but any set of seams: the angle of J's point is seen through every join between I and J,
    nearest J first (a turn adds +a going down the loop, -a going up; a mirror flips the sign of everything so far)"""
    seams = SEAMSET if seams is None else seams
    r = torch.sigmoid(net.r_raw); z = torch.sigmoid(net.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]; s = (t + z).reshape(-1)
    rr, th = r.repeat(T), net.th.repeat(T); N = T * K
    si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = (si[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K)
    u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]
    if OPEN: m = torch.round(raw / T) == 0; I, J, raw = I[m], J[m], raw[m]          # no pairs across the cut
    dz = raw - T * torch.round(raw / T)
    so = si[J] - si[I]; so = so - T * torch.round(so.float() / T).long(); up = so > 0
    sg = torch.ones(len(I)); c = torch.zeros(len(I))
    for k in range(2):
        jn = torch.where(up, (si[J] - k) % T, (si[J] + 1 + k) % T); valid = k < so.abs()
        for j, kind in seams.items():
            mk = valid & (jn == j)
            if kind == 'mirror': sg = torch.where(mk, -sg, sg); c = torch.where(mk, -c, c)
            else: c = c + mk.float() * ROT[kind] * torch.where(up, 1.0, -1.0)
    thJ = sg * th[J] + c
    dv = torch.stack([rr[J] * torch.cos(thJ) - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N, s


def make_net(seed):
    net = W2.Vol(seed); g = torch.Generator().manual_seed(seed + 7)
    net.grec = torch.nn.Parameter(0.5 * torch.randn(K, D, generator=g))        # how much each point takes in of the recall signal
    return net


def comps(s, a, ph, shift):
    """the three waves at axis coordinate s - shift: (B, N, 3), unit variance in total"""
    x = (s[None, :] - shift[:, None])[..., None]
    return math.sqrt(2) * a[:, None, :] * torch.cos(2 * math.pi * x / LAM + ph[:, None, :]) / math.sqrt(3)


def run(net, a, ph, G, noise, seams=None, deaf=False):
    """-> list of (answer (B,N), true components (B,N,3)) for the last 2 recall steps"""
    I, J, bd, ax, N, s = bands(net, seams); s = s.detach(); Bn = len(a)
    Ws = torch.zeros(8, N, N); w = torch.cat([bd, bd * ax[:, None]], 1).T
    Ws = Ws.index_put((torch.arange(8)[:, None].expand(8, len(I)), I[None].expand(8, -1), J[None].expand(8, -1)), w)
    Ms = torch.cat([net.B, net.G], 0); ND = N * D
    Wbig = torch.einsum('kij,kde->idje', Ws, Ms).reshape(ND, ND) * (0 if deaf else 1)
    gin = net.gin.repeat(T, 1, 1); bias = net.bias.repeat(T, 1); grec = net.grec.repeat(T, 1); ro = net.ro.repeat(T, 1)
    shown = comps(s, a, ph, torch.zeros(Bn)).sum(-1)
    store = gin[None, :, :, 0] * shown[..., None] + gin[None, :, :, 1] + bias; idle = bias[None].expand(Bn, N, D); recall = grec + bias
    h = torch.zeros(Bn, N, D); outs = []; kinds = ['A'] * 3 + ['.'] * G + ['R'] * 4
    for st, kd in enumerate(kinds):
        heard = (h.reshape(Bn, ND) @ Wbig.T).reshape(Bn, N, D)
        dr = store if kd == 'A' else (recall if kd == 'R' else idle)
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(h @ net.A.T + heard + dr)
        if noise: h = h + noise * torch.randn_like(h)
        if kd == 'R' and st >= len(kinds) - 2:
            tau = st - 2                                                       # steps since the last store step
            sh = torch.full((Bn,), V * tau if MODE == 'travel' else 0.0)
            outs.append(((h * ro).sum(-1) + net.c, comps(s, a, ph, sh)))
    return outs, s


def patterns(g, B):
    return torch.ones(B, 3), 2 * math.pi * torch.rand(B, 3, generator=g)


@torch.no_grad()
def score(outs, s):
    r = dict(kept=0.0, coarse=0.0, middle=0.0, fine=0.0, amp_coarse=0.0, amp_middle=0.0, amp_fine=0.0)
    for y, X in outs:
        tg = X.sum(-1); r['kept'] += float(1 - ((y - tg) ** 2).mean() / tg.var()) / len(outs)
        co = torch.linalg.lstsq(X, y[..., None]).solution[..., 0].mean(0)
        for i, nm in enumerate(('coarse', 'middle', 'fine')):
            e = torch.exp(-2j * math.pi * s / LAM[i]); ay = (y.to(torch.complex64) @ e).abs(); ax = (X[..., i].to(torch.complex64) @ e).abs()
            r[nm] += float(co[i]) / len(outs); r['amp_' + nm] += float((ay / ax).mean()) / len(outs)
    return r


@torch.no_grad()
def test(net, B=200, seams=None, gaps=(0, 20, 80, 320), deaf=False):
    out = {}
    for G in gaps:
        g = torch.Generator().manual_seed(777 + G); torch.manual_seed(777 + G); a, ph = patterns(g, B)
        outs, s = run(net, a, ph, G, W2.NOISE, seams, deaf); out[f'g{G}'] = score(outs, s)
    return out


def main():
    torch.manual_seed(SEED); g = torch.Generator().manual_seed(SEED + 100); rng = np.random.default_rng(SEED)
    net = make_net(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(STEPS + 1):
        if step % 500 == 0 or step == STEPS:
            r = test(net, B=60 if step < STEPS else 200, gaps=(20, 320) if step < STEPS else (0, 20, 80, 320)); hist.append(dict(step=step, **{k: v['kept'] for k, v in r.items()}))
            print(f'{NAME} step {step} ' + '  '.join(f"{k} kept {v['kept']:.3f} (c {v['coarse']:.2f} m {v['middle']:.2f} f {v['fine']:.2f})" for k, v in r.items()) + f' {time.time() - t0:.0f}s', flush=True)
        if step == STEPS: break
        a, ph = patterns(g, 32); G = int(rng.integers(GMIN, 41)); outs, _ = run(net, a, ph, G, W2.NOISE)
        loss = sum(((y - X.sum(-1)) ** 2).mean() for y, X in outs) / len(outs)                          # the target has variance 1
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step == int(STEPS * 0.7):
            for q in opt.param_groups: q['lr'] = 0.003
    res = dict(final=r, deaf=test(net, gaps=(20, 320), deaf=True))
    for k, v in res['final'].items(): print(f'{NAME} test {k}: ' + ' '.join(f'{a} {b:.3f}' for a, b in v.items()), flush=True)
    print(f"{NAME} hearing off: " + '  '.join(f"{k} kept {v['kept']:.3f}" for k, v in res['deaf'].items()), flush=True)
    json.dump(dict(name=NAME, mode=MODE, seams=SEAMS, seamset={str(k): v for k, v in SEAMSET.items()}, seed=SEED, steps=STEPS, v=V, T=T, lam=LAM.tolist(), hist=hist, test=res,
                   params=sum(p.numel() for p in net.parameters()), minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')


if __name__ == '__main__':
    main()
