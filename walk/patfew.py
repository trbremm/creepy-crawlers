"""Pattern memory with fewer neurons than the pattern has points (owner, 2026-12-06: "yes for fewer neurons. Otherwise we are just
approximating normal networks").   ARM=blur|axes M=24|96 SEED=1 python patfew.py -> runs/patfew_<arm>_m<M>_<seed>.pt, results/patfew_<arm>_m<M>_<seed>.json
The pattern lives on 12 x 8 = 96 points (three waves: wavelength 8, 4, 2.3). The tissue has M neurons spread over the same area
(M=24: a 6 x 4 lattice, one neuron per 2 x 2 points; M=96: one per point, the reference). Every link follows from positions only:
  seeing    - a neuron sees ONE sum of the points around it, each weighted by nearness;            arm `axes`: plus two sums along the volume's axes
              (points on one side count plus, on the other minus: the local slope of the pattern);
  hearing   - neuron to neuron, one nearness sum (as patmem `near`);
  answering - a point's value is the nearness-weighted average of what the neurons around it say;  arm `axes`: each neuron also says a slope
              along each axis, which the point applies to its own offset from that neuron.
One rule for every neuron. Which end of an axis is plus is drawn at random for every batch. Lessons and scores as patmem.py."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); E = os.environ.get
from memschool import sched
torch.set_num_threads(1)
ARM, MN, CH, HID, NOISE = E('ARM', 'axes'), int(E('M', '24')), int(E('CH', '4')), int(E('HID', '16')), float(E('NOISE', '0.05'))
NX, NY, LAM = 12, 8, (8.0, 4.0, 2.3); KA = 3 if ARM == 'axes' else 1
PT = np.stack(np.meshgrid(np.arange(NX), np.arange(NY), indexing='ij'), -1).reshape(-1, 2).astype(float)
ST = {96: 1, 24: 2, 6: 4}[MN]; NE = np.stack(np.meshgrid(np.arange(NX // ST), np.arange(NY // ST), indexing='ij'), -1).reshape(-1, 2) * ST + (ST - 1) / 2.0


def near(a, b, sig, rmax, self0=False):
    d = b[None] - a[:, None]; r = np.sqrt((d ** 2).sum(-1)); W = np.exp(-(r / sig) ** 2) * (r < rmax)
    if self0: np.fill_diagonal(W, 0)
    return W, d


def geometry(rng):
    """-> seeing [KA, M, P], hearing [M, M], answering [KA, P, M] (rows of the first answering matrix sum to 1)"""
    sg = rng.choice([-1.0, 1.0], 2); Wi, di = near(NE, PT, 0.7 * ST + 0.3, 1.6 * ST + 0.6); Wh, _ = near(NE, NE, 0.7 * ST, 1.6 * ST, True); Wo, do = near(PT, NE, 0.7 * ST + 0.3, 1.6 * ST + 0.6)
    Wi = Wi / Wi.sum(1, keepdims=True); Wo = Wo / Wo.sum(1, keepdims=True)
    see = [Wi] + ([Wi * di[..., k] * sg[k] / ST for k in (0, 1)] if KA == 3 else []); ans = [Wo] + ([-Wo * do[..., k] * sg[k] / ST for k in (0, 1)] if KA == 3 else [])
    t = lambda a: torch.tensor(np.stack(a), dtype=torch.float32)
    return t(see), torch.tensor(Wh, dtype=torch.float32), t(ans)


def fields(rng, B):
    th, ph = rng.uniform(0, 2 * np.pi, (B, 3, 1)), rng.uniform(0, 2 * np.pi, (B, 3, 1)); k = 2 * np.pi / np.array(LAM)[None, :, None]
    return torch.tensor(np.sqrt(2) * np.cos(k * (PT[:, 0] * np.cos(th) + PT[:, 1] * np.sin(th)) + ph), dtype=torch.float32)


class Vol(nn.Module):
    def __init__(s):
        super().__init__(); mlp = lambda i, o: nn.Sequential(nn.Linear(i, HID), nn.Tanh(), nn.Linear(HID, o)); nin = CH + KA + 2 + CH
        s.msg, s.upd, s.gate, s.out = mlp(CH, CH), mlp(nin, CH), mlp(nin, CH), mlp(CH, KA)

    def run(s, geo, pats, steps, noise=0.0, deaf=False):
        see, hear, ans = geo; B = pats['A'].shape[0]; M = hear.shape[0]; h = torch.zeros(B, M, CH); z0 = torch.zeros(B, M, 1); zs = torch.zeros(B, M, KA); outs = []
        for kind in steps:
            x = torch.einsum('kmp,bp->bmk', see, pats[kind]) if kind in pats else zs
            inp = torch.cat([h, x, z0 + (kind in 'AB'), z0 + (kind == 'R'), torch.einsum('mn,bnc->bmc', hear, s.msg(h)) * (0 if deaf else 1)], 2)
            g = torch.sigmoid(s.gate(inp)); h = (1 - g) * h + g * torch.tanh(s.upd(inp))
            if noise: h = h + noise * torch.randn_like(h)
            if kind == 'R': outs.append(torch.einsum('kpm,bmk->bp', ans, s.out(h)))
        return torch.stack(outs[-2:], 0).mean(0)


def episode(rng, B, G, nd, ow):
    steps = sched(rng, G, nd, ow, 0, True); comp = {k: fields(rng, B) for k in set(steps) - {'.', 'R'}}; pats = {k: v.sum(1) / np.sqrt(3) for k, v in comp.items()}; t = 'B' if ow else 'A'
    return steps, pats, pats[t], comp[t]


def test(net, geo, seed=777, B=200, noise=NOISE):
    out = {}
    with torch.no_grad():
        for G in (0, 20, 80, 320):
            for name, (nd, ow) in dict(plain=(0, 0), distract=(2, 0), overwrite=(1, 1)).items():
                if G in (0, 80) and name != 'plain': continue
                for deaf in ((False, True) if name == 'plain' and G else (False,)):
                    rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt, comp = episode(rng, B, G, nd, ow); y = net.run(geo, pats, steps, noise, deaf)
                    X = comp.transpose(1, 2) / np.sqrt(3); sc = torch.linalg.solve(X.transpose(1, 2) @ X, X.transpose(1, 2) @ y[..., None])[..., 0].mean(0).tolist()
                    out[f'{name}_g{G}' + ('_deaf' if deaf else '')] = dict(kept=1 - float(((y - tgt) ** 2).mean() / tgt.var()), coarse=sc[0], middle=sc[1], fine=sc[2])
    return out


def main():
    seed, T = int(E('SEED', '1')), int(E('STEPS', '3000')); torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Vol(); opt = torch.optim.Adam(net.parameters(), 3e-3)
    name = f'patfew_{ARM}_m{MN}_{seed}' + E('TAG', ''); npar = sum(p.numel() for p in net.parameters()); t0 = time.time(); hist = []; gt = geometry(np.random.default_rng(5))
    for it in range(T + 1):
        if it % 500 == 0 or it == T:
            r = test(net, gt, B=60 if it < T else 200); hist.append(dict(step=it, **{k: r[k]['kept'] for k in ('plain_g20', 'plain_g320')}))
            print(f"step {it:5d}  " + '  '.join(f"{k} kept {r[k]['kept']:.3f} (coarse {r[k]['coarse']:.2f} middle {r[k]['middle']:.2f} fine {r[k]['fine']:.2f})" for k in ('plain_g20', 'plain_g320')) + f"  {time.time() - t0:5.0f}s", flush=True)
        if it == T: break
        steps, pats, tgt, _ = episode(rng, 32, int(rng.integers(8, 41)), int(rng.integers(0, 3)), int(rng.random() < 0.3))
        loss = F.mse_loss(net.run(geometry(rng), pats, steps, NOISE), tgt)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(T * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    torch.save(dict(state=net.state_dict(), arm=ARM, m=MN, ch=CH, hid=HID), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(arm=ARM, m=MN, seed=seed, steps=T, ch=CH, hid=HID, noise=NOISE, lam=LAM, nparams=npar), history=hist, test=r, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers, {MN} neurons for 96 points), kept / coarse / middle / fine: " + '  '.join(f"{k}: " + '/'.join(f'{x:.2f}' for x in v.values()) for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
