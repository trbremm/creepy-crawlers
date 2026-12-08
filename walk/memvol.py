"""Memory school in a volume wired by proximity only (owner, 2026-12-06: "I thought we worked with volumes and neurons proximity, not wiring").
  GEO=square|two|jitter SEED=1 python memvol.py -> runs/memvol_<geo>_<seed>.pt, results/memvol_<geo>_<seed>.json
Neurons sit at points in space. The ONLY wiring is nearness: neuron i hears one sum of its neighbours' messages, each weighted by
exp(-(distance / 0.7)^2), nothing beyond distance 1.6, no labels, no sides. One rule for every neuron; a neuron is told nothing about where it is.
Geometries (x and y wrap round):
  square - one flat 6 x 6 lattice, spacing 1 (every neuron has the same, mirror-symmetric surroundings);
  two    - two 6 x 6 lattices, the second shifted by (0.35, 0.15) and 0.7 above the first (an overlay with an offset: 72 neurons);
  jitter - the 6 x 6 lattice with every neuron moved at random (sd 0.2 in x, y and depth); a NEW random layout for every training batch.
Lessons as memschool.py, activity only: hold, resist, overwrite, and damage (25% of the neurons silenced for 5 steps)."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); E = os.environ.get
from memschool import sched
torch.set_num_threads(1)
CH, HID, SIG, RMAX = int(E('CH', '8')), int(E('HID', '16')), float(E('SIG', '0.7')), float(E('RMAX', '1.6'))
NN = int(E('NN', '0'))                                                                                   # 1: plain nearest neighbours: everything within distance 1 at strength 1, nothing else
# DOT=1 (owner, 2026-12-06: "Not only nearness, let's use dot product of the positions too"; "So, projection along the volume axis"; "their eigen vectors
# are the axis"): the volume's own axes are the eigenvectors of the spread of its neurons' positions (longest first). Besides the nearness sum a neuron hears
# three more sums, one per axis, each neighbour weighted by nearness x (how far along that axis the neighbour lies from the listener). Which end of an axis
# counts as plus is arbitrary: it is drawn at random for every layout. WRAP=0: the volume has edges (a wrapped volume has no shape and so no axes).
DOT, WRAP, NX, NY = int(E('DOT', '0')), int(E('WRAP', '1')), int(E('NX', '6')), int(E('NY', '6'))


def geometry(kind, rng):
    """-> hearing weights [K, N, N] (K = 1: nearness; K = 4 with DOT: + the three axis projections), each neuron's distance from the middle (edge = 1), axes [3, 3]"""
    xy = np.stack(np.meshgrid(np.arange(NX), np.arange(NY), indexing='ij'), -1).reshape(-1, 2).astype(float); p = np.concatenate([xy, np.zeros((NX * NY, 1))], 1)
    if kind == 'two': q = p.copy(); q[:, 0] += 0.35; q[:, 1] += 0.15; q[:, 2] = 0.7; p = np.concatenate([p, q], 0)
    if kind == 'jitter': p = p + rng.normal(0, 0.2, p.shape)
    d = p[None] - p[:, None]                                                                                # d[i, j]: from listener i to neighbour j
    if WRAP: d[..., 0] -= NX * np.round(d[..., 0] / NX); d[..., 1] -= NY * np.round(d[..., 1] / NY)
    r = np.sqrt((d ** 2).sum(-1)); W = (r < 1.01).astype(float) if NN else np.exp(-(r / SIG) ** 2) * (r < RMAX); np.fill_diagonal(W, 0); c = p - p.mean(0)
    ev, ax = np.linalg.eigh(c.T @ c / len(c)); ax = ax[:, ::-1].T * rng.choice([-1.0, 1.0], (3, 1))             # rows: axes, longest first, random sign
    rad = np.sqrt((c ** 2).sum(1)); Ws = [W] + ([W * (d @ a) for a in ax] if DOT else [])
    return torch.tensor(np.stack(Ws), dtype=torch.float32), rad / rad.max(), ax


class Vol(nn.Module):
    def __init__(s):
        super().__init__(); mlp = lambda i, o: nn.Sequential(nn.Linear(i, HID), nn.Tanh(), nn.Linear(HID, o))
        nin = CH + 3 + CH * (4 if DOT else 1); s.msg, s.upd, s.gate, s.out = mlp(CH, CH), mlp(nin, CH), mlp(nin, CH), mlp(CH, 1)

    def run(s, W, pats, steps, noise=0.0, deaf=False):
        B, N = pats['A'].shape; h = torch.zeros(B, N, CH); z0 = torch.zeros(B, N, 1); outs = []
        for kind in steps:
            x = pats[kind][..., None] if kind in pats and kind != 'P' else z0
            heard = torch.einsum('kij,bjc->bikc', W, s.msg(h)).flatten(2) * (0 if deaf else 1)
            inp = torch.cat([h, x, z0 + (kind in 'AB'), z0 + (kind == 'R'), heard], 2); g = torch.sigmoid(s.gate(inp)); h = (1 - g) * h + g * torch.tanh(s.upd(inp))
            if noise: h = h + noise * torch.randn_like(h)
            if kind == 'P': h = h * (1 - pats['P'][..., None])
            if kind == 'R': outs.append(s.out(h)[..., 0])
        return torch.stack(outs[-2:], 0).mean(0)


def episode(rng, N, B, G, nd, ow, patch, last=False):
    steps = sched(rng, G, nd, ow, 0, last, patch > 0); pats = {k: torch.tensor(rng.integers(0, 2, (B, N)) * 2.0 - 1, dtype=torch.float32) for k in set(steps) - {'.', 'P', 'R'}}
    if patch: pats['P'] = torch.tensor(rng.random((B, N)) < patch, dtype=torch.float32)
    return steps, pats, pats['B' if ow else 'A']


def test(net, geo, seed=777, B=200):
    out = {}; grng = np.random.default_rng(seed + 5); W, rad, _ = geometry(geo, grng); N = W.shape[1]; inner = torch.tensor(rad < 0.6)[None]        # for jitter: one fresh layout never trained on
    with torch.no_grad():
        for G in (20, 320):
            for name, (nd, ow) in dict(plain=(0, 0), distract=(2, 0), overwrite=(1, 1)).items():
                rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt = episode(rng, N, B, G, nd, ow, 0, True)
                out[f'{name}_g{G}'] = dict(bits=float(((net.run(W, pats, steps, 0.05) > 0) == (tgt > 0)).float().mean()))
            for pf in (0.1, 0.25, 0.5):
                for deaf in (False, True):
                    rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt = episode(rng, N, B, G, 0, 0, pf, True)
                    if deaf and pf != 0.25: continue                                                                          # deaf control (cannot hear at all) only at 25%
                    ok = (net.run(W, pats, steps, 0.05, deaf=deaf) > 0) == (tgt > 0); hit = pats['P'] > 0
                    out[f'patch{int(pf * 100)}_g{G}' + ('_deaf' if deaf else '')] = dict(bits=float(ok.float().mean()), silenced=float(ok[hit].float().mean()), spared=float(ok[~hit].float().mean()), silenced_inner=float(ok[hit & inner].float().mean()), silenced_outer=float(ok[hit & ~inner].float().mean()))
    return out


def main():
    geo, seed, T = E('GEO', 'square'), int(E('SEED', '1')), int(E('STEPS', '3000')); torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Vol(); opt = torch.optim.Adam(net.parameters(), 3e-3)
    name = f'memvol_{geo}_{seed}' + E('TAG', ''); npar = sum(p.numel() for p in net.parameters()); t0 = time.time(); hist = []; W = geometry(geo, rng)[0]
    for it in range(T + 1):
        if it % 500 == 0 or it == T:
            r = test(net, geo, B=60 if it < T else 200); hist.append(dict(step=it, plain=r['plain_g20']['bits'], silenced=r['patch25_g20']['silenced'], spared=r['patch25_g20']['spared']))
            print(f"step {it:5d}  hold {r['plain_g20']['bits']:.3f}  overwrite {r['overwrite_g20']['bits']:.3f}  after 25% damage: silenced {r['patch25_g20']['silenced']:.3f} spared {r['patch25_g20']['spared']:.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == T: break
        if geo == 'jitter' or DOT: W = geometry(geo, rng)[0]                                                          # new layout (jitter) / new axis signs (DOT) for every batch
        steps, pats, tgt = episode(rng, W.shape[1], 32, int(rng.integers(8, 41)), int(rng.integers(0, 3)), int(rng.random() < 0.3), 0.25 * (rng.random() < 0.5))
        loss = F.binary_cross_entropy_with_logits(net.run(W, pats, steps, 0.05), (tgt > 0).float())
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(T * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    torch.save(dict(state=net.state_dict(), geo=geo, ch=CH, hid=HID), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(geo=geo, seed=seed, steps=T, ch=CH, hid=HID, nparams=npar, sig=SIG, rmax=RMAX, dot=DOT, wrap=WRAP, nx=NX, ny=NY), history=hist, test=r, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers): " + '  '.join(f"{k}: " + '/'.join(f'{x:.1%}' for x in v.values()) for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
