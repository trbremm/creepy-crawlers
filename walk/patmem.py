"""Working memory as approximation of a pattern (owner, 2026-12-06: "We are not trying to create error correction in the encoding";
"We are trying to approximate patterns").   ARM=solo|near|axes SEED=1 python patmem.py -> runs/patmem_<arm>_<seed>.pt, results/patmem_<arm>_<seed>.json
A volume of neurons at points in space (flat NX x NY lattice with edges), wired by nearness only (memvol.geometry). One rule for every neuron.
The pattern is a smooth field of real numbers over the volume: three waves laid over each other, coarse (wavelength 8), middle (4) and
fine (2.3), each with a random direction and phase, equal strength. Every neuron is shown its own value for 3 steps with the "store" line; later
the "recall" line asks it for the value. Nothing is silenced or damaged: what makes the memory an approximation is only the noise every neuron
always has (0.05 per step), which a single neuron holding a real number cannot undo.
Arms: solo (hears nobody), near (one sum weighted by nearness), axes (plus three sums along the volume's own eigen-axes).
Scores: share of the pattern kept (1 - squared error / variance), and how much of each of the three scales is kept (1 = all, 0 = nothing)."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); E = os.environ.get
import memvol as M
from memschool import sched
torch.set_num_threads(1)
ARM, CH, HID, NX, NY, NOISE = E('ARM', 'near'), int(E('CH', '4')), int(E('HID', '16')), int(E('NX', '12')), int(E('NY', '8')), float(E('NOISE', '0.05'))
M.DOT, M.WRAP, M.NX, M.NY = int(ARM == 'axes'), 0, NX, NY
LAM = (8.0, 4.0, 2.3); XY = np.stack(np.meshgrid(np.arange(NX), np.arange(NY), indexing='ij'), -1).reshape(-1, 2).astype(float)


def fields(rng, B):
    """-> the three waves [B, 3, N], each of variance 1"""
    th, ph = rng.uniform(0, 2 * np.pi, (B, 3, 1)), rng.uniform(0, 2 * np.pi, (B, 3, 1)); k = 2 * np.pi / np.array(LAM)[None, :, None]
    return torch.tensor(np.sqrt(2) * np.cos(k * (XY[:, 0] * np.cos(th) + XY[:, 1] * np.sin(th)) + ph), dtype=torch.float32)


class Vol(nn.Module):
    def __init__(s):
        super().__init__(); mlp = lambda i, o: nn.Sequential(nn.Linear(i, HID), nn.Tanh(), nn.Linear(HID, o)); s.K = {'solo': 0, 'near': 1, 'axes': 4}[ARM]
        nin = CH + 3 + CH * s.K; s.msg, s.upd, s.gate, s.out = mlp(CH, CH), mlp(nin, CH), mlp(nin, CH), mlp(CH, 1)

    def run(s, W, pats, steps, noise=0.0, deaf=False):
        B, N = pats['A'].shape; h = torch.zeros(B, N, CH); z0 = torch.zeros(B, N, 1); outs = []
        for kind in steps:
            x = pats[kind][..., None] if kind in pats else z0; inp = [h, x, z0 + (kind in 'AB'), z0 + (kind == 'R')]
            if s.K: inp.append(torch.einsum('kij,bjc->bikc', W, s.msg(h)).flatten(2) * (0 if deaf else 1))
            inp = torch.cat(inp, 2); g = torch.sigmoid(s.gate(inp)); h = (1 - g) * h + g * torch.tanh(s.upd(inp))
            if noise: h = h + noise * torch.randn_like(h)
            if kind == 'R': outs.append(s.out(h)[..., 0])
        return torch.stack(outs[-2:], 0).mean(0)


def episode(rng, B, G, nd, ow):
    steps = sched(rng, G, nd, ow, 0, True); comp = {k: fields(rng, B) for k in set(steps) - {'.', 'R'}}; pats = {k: v.sum(1) / np.sqrt(3) for k, v in comp.items()}; t = 'B' if ow else 'A'
    return steps, pats, pats[t], comp[t]


def test(net, W, seed=777, B=200, noise=NOISE):
    out = {}
    with torch.no_grad():
        for G in (20, 80, 320):
            for name, (nd, ow) in dict(plain=(0, 0), distract=(2, 0), overwrite=(1, 1)).items():
                if G == 80 and name != 'plain': continue
                for deaf in ((False, True) if net.K and name == 'plain' else (False,)):
                    rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt, comp = episode(rng, B, G, nd, ow); y = net.run(W, pats, steps, noise, deaf)
                    kept = 1 - float(((y - tgt) ** 2).mean() / tgt.var()); X = comp.transpose(1, 2) / np.sqrt(3); sc = torch.linalg.solve(X.transpose(1, 2) @ X, X.transpose(1, 2) @ y[..., None])[..., 0].mean(0).tolist()   # per pattern: best fit of the recalled field by the three true waves
                    out[f'{name}_g{G}' + ('_deaf' if deaf else '')] = dict(kept=kept, coarse=sc[0], middle=sc[1], fine=sc[2])
    return out


def main():
    seed, T = int(E('SEED', '1')), int(E('STEPS', '3000')); torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Vol(); opt = torch.optim.Adam(net.parameters(), 3e-3)
    name = f'patmem_{ARM}_{seed}' + E('TAG', ''); npar = sum(p.numel() for p in net.parameters()); t0 = time.time(); hist = []; Wt = M.geometry('square', np.random.default_rng(5))[0]
    for it in range(T + 1):
        if it % 500 == 0 or it == T:
            r = test(net, Wt, B=60 if it < T else 200); hist.append(dict(step=it, **{k: r[k]['kept'] for k in ('plain_g20', 'plain_g320', 'overwrite_g20')}))
            print(f"step {it:5d}  " + '  '.join(f"{k} kept {r[k]['kept']:.3f} (coarse {r[k]['coarse']:.2f} middle {r[k]['middle']:.2f} fine {r[k]['fine']:.2f})" for k in ('plain_g20', 'plain_g320')) + f"  overwrite {r['overwrite_g20']['kept']:.3f}  {time.time() - t0:5.0f}s", flush=True)
        if it == T: break
        W = M.geometry('square', rng)[0]                                                                    # same lattice; new random signs of the axes every batch
        steps, pats, tgt, _ = episode(rng, 32, int(rng.integers(8, 41)), int(rng.integers(0, 3)), int(rng.random() < 0.3))
        loss = F.mse_loss(net.run(W, pats, steps, NOISE), tgt)
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(T * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    r2 = test(net, Wt, noise=2 * NOISE); torch.save(dict(state=net.state_dict(), arm=ARM, ch=CH, hid=HID), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(arm=ARM, seed=seed, steps=T, ch=CH, hid=HID, nx=NX, ny=NY, noise=NOISE, lam=LAM, nparams=npar), history=hist, test=r, test_noise2x=r2, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers), kept / coarse / middle / fine: " + '  '.join(f"{k}: " + '/'.join(f'{x:.2f}' for x in v.values()) for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
