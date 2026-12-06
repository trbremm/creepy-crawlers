"""Looping point-cloud ribbon, analog task: continue a smooth pattern over the part of the ribbon that was not shown
(owner, 2026-12-06: "A carry is a digital issue"; earlier: "We are trying to approximate patterns", "extrapolation is something
that can loop indefinitely towards its ends").

Same volume as ribbon.py (imports its Ribbon): points in a solid cylinder, one number per point, NO learned links, the strength
between two points is a shared function of their separation only (AXIS=1 adds a shared function times the separation along the
axis). Training moves the points. LOOP=1 closes the axis on itself; LOOP=0 is the open control.

Pattern along the axis: f(z) = sum_k a_k sin(2 pi z / lam_k + phi_k), lam = 8, 4, 2 slices (coarse, middle, fine), random
amplitudes (sd 1/sqrt(3) each) and phases. The first V=6 slices are shown: every point there gets the value of f at its own place
(and a 'shown' flag). The other slices get nothing and every point there must answer f at its own place. A sum of 3 waves obeys a
local rule along the axis (each value is a fixed mix of the values just behind it), so local dynamics can in principle carry it on
forever; errors may grow on the way.
Train: 16 slices (6 shown, 10 hidden), settle 20-30 steps, scored at S and S+8, noise 0.05. Test: 16, 32, 64, 128 slices
(hidden 10, 26, 58, 122), settle 3 x hidden. Score = share kept, 1 - squared error / variance of f, binned by how far a hidden
slice is from the shown part going UP the axis (1-4, 5-10, 11-26, 27-58, 59-122 slices). On the loop the top of the hidden part
touches the shown part again from below: that is the loop's whole point here, and also why the bins are by distance going up.

  LOOP=1 AXIS=0 SEED=1 python wave.py     -> results/wave_L1_A0_s1.json, runs/wave_L1_A0_s1.pt
"""
import os, sys, json, time, math
import numpy as np, torch, warnings
warnings.filterwarnings('ignore'); torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ribbon as RB
LOOP, AXIS, SEED = RB.LOOP, RB.AXIS, RB.SEED
STEPS, BATCH, LR, NOISE = RB.E('STEPS', 4000), 64, RB.E('LR', 0.01), RB.NOISE
V, TTRAIN = 6, 16
LAM = torch.tensor([8.0, 4.0, 2.0])
TAG = os.environ.get('TAG', ''); NAME = f'wave_L{LOOP}_A{AXIS}_s{SEED}{TAG}'
BINS = [(1, 4), (5, 10), (11, 26), (27, 58), (59, 122)]

def patterns(g, B):
    a = torch.randn(B, 3, generator=g) / math.sqrt(3); ph = 2 * math.pi * torch.rand(B, 3, generator=g); return a, ph

def f_at(z, a, ph):  # z: (N,), a, ph: (B,3) -> (B,N)
    return (a[:, None, :] * torch.sin(2 * math.pi * z[None, :, None] / LAM + ph[:, None, :])).sum(-1)

def run(net, a, ph, T, steps, noise=0.0, record=None):
    B = len(a); sparse = T > 24; K = RB.K
    W = net.weights(T, LOOP, sparse); p = net.points(T); z = p[:, 2].detach()
    shown = (torch.arange(T * K) // K < V).float()
    target = f_at(z, a, ph)
    drive = net.gin[:, 0].repeat(T) * target * shown + net.gin[:, 1].repeat(T) * shown + net.bias.repeat(T)
    h = torch.zeros(B, T * K); outs = {}
    for s in range(1, max(steps) + 1):
        hw = torch.sparse.mm(W, h.T).T if sparse else h @ W.T
        h = (1 - RB.ALPHA) * h + RB.ALPHA * torch.tanh(hw + drive)
        if noise: h = h + noise * torch.randn_like(h)
        if record is not None: record.append(h[0].detach().clone())
        if s in steps: outs[s] = h * net.ro.repeat(T) + net.c
    return [outs[s] for s in steps], target, shown

@torch.no_grad()
def evaluate(net, g, B=200):
    res = {}; K = RB.K
    for T in (16, 32, 64, 128):
        H = T - V; S = 3 * H; a, ph = patterns(g, B)
        (o1, o2), y, shown = run(net, a, ph, T, [S, S + 20])
        sl = torch.arange(T * K) // K; dist = sl - V + 1   # 1 = first hidden slice above the shown part
        r = {}
        for nm, o in (('S', o1), ('S+20', o2)):
            e = ((o - y) ** 2); var = (y ** 2).mean()   # f has mean zero
            hid = shown == 0
            rr = dict(all=float(1 - e[:, hid].mean() / var))
            for lo, hi in BINS:
                m = hid & (dist >= lo) & (dist <= hi)
                if m.any(): rr[f'{lo}-{hi}'] = float(1 - e[:, m].mean() / var)
            r[nm] = rr
        # does the answer keep the fine wave? fit recalled field over hidden points by the three true waves (least squares per sample)
        z = net.points(T)[:, 2]; hid = shown == 0
        basis = torch.stack([torch.sin(2 * math.pi * z[hid][:, None] / LAM), torch.cos(2 * math.pi * z[hid][:, None] / LAM)], -1).flatten(1)  # (n,6)
        coef = torch.linalg.lstsq(basis, o1[:, hid].T).solution.T  # (B,6)
        true = torch.linalg.lstsq(basis, y[:, hid].T).solution.T
        ampf = lambda c: torch.sqrt(c.reshape(-1, 3, 2).pow(2).sum(-1))
        r['scale_kept'] = (ampf(coef) / ampf(true).clamp(min=1e-3)).median(0).values.tolist()  # coarse, middle, fine
        r['moving'] = float(((o1 - o2) ** 2).mean() / (y ** 2).mean())
        res[T] = r
    return res

if __name__ == '__main__':
    torch.manual_seed(SEED); g = torch.Generator().manual_seed(SEED + 100)
    net = RB.Ribbon(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR); H = TTRAIN - V; hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        a, ph = patterns(g, BATCH); S = int(torch.randint(2 * H, 3 * H + 1, (1,), generator=g))
        (o1, o2), y, shown = run(net, a, ph, TTRAIN, [S, S + 8], noise=NOISE)
        hid = shown == 0
        loss = sum(((o - y.detach()) ** 2)[:, hid].mean() for o in (o1, o2)) / 2 / (y ** 2).mean().detach()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, loss=loss.item())); print(f'{NAME} step {step} kept {1 - loss.item():.3f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, torch.Generator().manual_seed(999))
    for T, r in ev.items():
        print(f'{NAME} test {T} slices: kept ' + ' '.join(f'{k} {v:.2f}' for k, v in r['S'].items()) + f' | +20: {r["S+20"]["all"]:.2f} | scales ' + ' '.join(f'{v:.2f}' for v in r['scale_kept']) + f' | moving {r["moving"]:.3f}', flush=True)
    with torch.no_grad():
        geo = dict(r=(RB.R * torch.sigmoid(net.r_raw)).tolist(), theta=net.th.tolist(), z=torch.sigmoid(net.z_raw).tolist(),
                   fa=net.fa.tolist(), ga=net.ga.tolist(), bias=net.bias.tolist(), gin=net.gin.tolist(), ro=net.ro.tolist())
    json.dump(dict(name=NAME, loop=LOOP, axis=AXIS, seed=SEED, K=RB.K, steps=STEPS, noise=NOISE, lr=LR, V=V, lam=LAM.tolist(), hist=hist,
                   test=ev, geometry=geo, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
