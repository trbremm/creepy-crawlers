"""Route school with a bit of volume (owner, 2026-12-06: "The sheet might need a bit of volume if that happens": if scale is to be handled by
smaller chambers / change of units, give the sheet depth).   SEED=1 python routevol.py -> runs/routevol_<seed>.pt, results/routevol_<seed>.json
Volume: the fine sheet (N x N) at the bottom; above it DEPTH - 1 smaller layers, each cell covering 2 x 2 cells of the layer below
(N, N/2, N/4: chambers with fewer neurons above). Wiring is local in all three directions: a cell talks to its linked neighbours in its
own layer, to the one cell above it and to the four cells below it. ONE rule for every cell of every layer (it is not told its layer).
A coarse cell is linked to its neighbour if any link crosses between the cells they cover. The goal is shown to the bottom layer only; the
read-out is at the bottom layer only (same as routeschool.py). Everything else (mazes, target, gate, noise, scores) as in routeschool.py.
Training: N from NS (8, 12), settle counts KS (16, 24; scaled with N / 8), DEPTH 3. Tests: 8, 16, 32 at K = 3N and 6N as before, and
at K = 24 for every size (the point of volume: a far goal should be reachable in few rounds through the upper layers)."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import routeschool as R
from routeschool import shift, batch, hand, score, DEV
E = os.environ.get
CH, HID, DEPTH = int(E('CH', '8')), int(E('HID', '16')), int(E('DEPTH', '3'))
KS, NS = [int(x) for x in E('KS', '16,24').split(',')], [int(x) for x in E('NS', '8,12').split(',')]


def coarsen(L):
    """links of the layer above: [B, 4, n, n] -> [B, 4, n/2, n/2]; linked if any link crosses between the two 2 x 2 blocks"""
    B, _, n, _ = L.shape; m = n // 2
    a = L[:, 0, 1::2, :].reshape(B, m, m, 2).amax(3); b = L[:, 1, 0::2, :].reshape(B, m, m, 2).amax(3)
    c = L[:, 2, :, 1::2].reshape(B, m, 2, m).amax(2); d = L[:, 3, :, 0::2].reshape(B, m, 2, m).amax(2)
    return torch.stack([a, b, c, d], 1)


class Volume(nn.Module):
    def __init__(s):
        super().__init__(); c = lambda i, o: nn.Conv2d(i, o, 1); mlp = lambda i, o: nn.Sequential(c(i, HID), nn.Tanh(), c(HID, o))
        s.msg, s.msgu, s.msgd = mlp(CH, CH), mlp(CH, CH), mlp(CH, CH); s.upd, s.gate = mlp(6 * CH + 1, CH), mlp(6 * CH + 1, CH); s.out = mlp(2 * CH, 1)

    def forward(s, L, g, K, noise=0.0, depth=None, cut=False):                                          # cut: silence the messages between layers (test of what depth carries)
        B, _, n, _ = L.shape; D = depth or DEPTH
        while D > 1 and (n % (2 ** (D - 1)) or n // 2 ** (D - 1) < 2): D -= 1
        Ls = [L]
        for _ in range(D - 1): Ls.append(coarsen(Ls[-1]))
        hs = [torch.zeros(B, CH, n >> l, n >> l, device=L.device) for l in range(D)]; gs = [g[:, None]] + [torch.zeros(B, 1, n >> l, n >> l, device=L.device) for l in range(1, D)]
        for _ in range(K):
            new = []
            for l in range(D):
                h = hs[l]; m = s.msg(h); ms = torch.stack([shift(m, k) * Ls[l][:, k:k + 1] for k in range(4)], 0)
                up = F.interpolate(s.msgu(hs[l + 1]), scale_factor=2, mode='nearest') if l + 1 < D else torch.zeros_like(h)                       # from the one cell above
                if l > 0: md = s.msgd(hs[l - 1]); dn = torch.cat([F.max_pool2d(md, 2), F.avg_pool2d(md, 2)], 1)                                    # from the four cells below
                else: dn = torch.zeros(B, 2 * CH, n, n, device=L.device)
                if cut: up, dn = torch.zeros_like(up), torch.zeros_like(dn)
                x = torch.cat([h, gs[l], ms.max(0).values, ms.sum(0) / Ls[l].sum(1, keepdim=True).clamp(min=1), up, dn], 1)
                z = torch.sigmoid(s.gate(x)); h = (1 - z) * h + z * torch.tanh(s.upd(x))
                new.append(h + noise * torch.randn_like(h) if noise else h)
            hs = new
        h = hs[0]; lg = torch.cat([s.out(torch.cat([h, shift(h, k)], 1)) for k in range(4)], 1)
        return lg.masked_fill(L == 0, -1e9)


def test(net, seed=999, depth=None):
    out = {}
    for n, B in ((8, 200), (16, 100), (32, 30)):
        rng = np.random.default_rng(seed + n); L, g, ok, d = batch(rng, n, B)
        for K in sorted({24, 3 * n, 6 * n}):
            with torch.no_grad(): a = score(net(L, g, K, depth=depth), L, ok, d, np.random.default_rng(1)); h = score(hand(L, g, K), L, ok, d, np.random.default_rng(1))
            out[f'n{n}_K{K}'] = dict(net=a, hand=h)
    return out


def main():
    seed, steps, B = int(E('SEED', '1')), int(E('STEPS', '3000')), 48; torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Volume().to(DEV); opt = torch.optim.Adam(net.parameters(), 3e-3)
    npar = sum(p.numel() for p in net.parameters()); name = f'routevol_{seed}' + E('TAG', ''); t0 = time.time(); hist = []
    for it in range(steps + 1):
        if it % 1000 == 0 or it == steps:
            r = test(net); hist.append(dict(step=it, **{k: v['net'] for k, v in r.items()}))
            print(f"step {it:5d}  " + '  '.join(f"{k} {v['net']['right']:.3f}/{v['net']['exact']:.2f}/{v['net']['arrive']:.2f}" for k, v in r.items() if k in ('n8_K24', 'n16_K24', 'n16_K48', 'n32_K24', 'n32_K96')) + f"  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        n = NS[it % len(NS)]; L, g, ok, d = batch(rng, n, B if n == 8 else B // 2); K = KS[int(rng.integers(len(KS)))] * n // 8
        lp = F.log_softmax(net(L, g, K, noise=0.05), 1); todo = torch.tensor(d > 0, device=DEV)
        loss = -torch.logsumexp(lp.masked_fill(ok == 0, -1e9), 1)[todo].mean()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(steps * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    r = test(net); r5 = test(net, depth=5); torch.save(dict(state=net.state_dict(), ch=CH, hid=HID, depth=DEPTH), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(seed=seed, steps=steps, ch=CH, hid=HID, depth=DEPTH, ks=KS, ns=NS, nparams=npar), history=hist, test=r, test_depth5=r5, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers): " + '  '.join(f"{k}: {v['net']['right']:.1%}/{v['net']['exact']:.0%}/{v['net']['arrive']:.0%} (hand {v['hand']['right']:.1%}/{v['hand']['exact']:.0%}/{v['hand']['arrive']:.0%})" for k, v in r.items()), flush=True)
    print(f"--- {name} with 5 layers where the sheet allows: " + '  '.join(f"{k}: {v['net']['right']:.1%}/{v['net']['exact']:.0%}/{v['net']['arrive']:.0%}" for k, v in r5.items()), flush=True)


if __name__ == '__main__':
    main()
