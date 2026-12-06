"""Memory school on raw activity (owner, 2026-12-06: doors are too high level; "I am trying to build more fundamental working memory";
activity and fast connections "could work as two different scales").
  ARM=act|act_solo|fast|fast_solo SEED=1 python memschool.py  -> runs/mem_<arm>_<seed>.pt, results/mem_<arm>_<seed>.json
Sheet of N x N cells (wrapped), CH numbers of activity per cell, ONE rule for every cell. No objects: a random pattern of on / off is
pressed on the cells for 3 steps together with a "store" line; later a "recall" line asks every cell for its bit.
Two scales of memory:
  activity  - the cell's own numbers h (gated update, noise during training);
  fast links - one number per link (to itself and to its 4 neighbours), changed by co-activity (learned projections, no bias: silent cells
               change nothing), fading at a learned rate; a link scales what comes in over it. Arms `fast*` only.
`*_solo`: cells cannot hear their neighbours (control: is local wiring used at all?).
Lessons inside one episode: hold through a gap; resist patterns pressed WITHOUT the store line; overwrite (a later pattern WITH the store
line replaces the first); wipe (activity forced to zero for 5 steps: only links can carry the pattern; trained in arms `fast*` only).
Trained on gaps 8..40 steps; tested on 20, 80, 320."""
import os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.environ.get
torch.set_num_threads(1)
CH, HID, R = int(E('CH', '8')), int(E('HID', '16')), 2
DIR = int(E('DIR', '0'))                                                                                                 # 1: a cell hears each of its 4 neighbours separately (default: only the max and the mean of the four)
SH = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]


def sched(rng, G, nd=0, ow=0, wipe=0, wipe_last=False, patch=0):
    """list of step kinds: 'A' first pattern (stored), 'B' overwrite (stored), 'D0'/'D1' distractors (not stored), 'W' wipe, '.' gap, 'R' recall"""
    blocks = [[f'D{i}'] * 3 for i in range(nd)] + ([['B'] * 3] if ow else []); rng.shuffle(blocks)
    if wipe: blocks.insert(len(blocks) if wipe_last else int(rng.integers(len(blocks) + 1)), ['W'] * 5)
    if patch: blocks.insert(len(blocks) if wipe_last else int(rng.integers(len(blocks) + 1)), ['P'] * 5)                # damage: some cells silenced
    free = max(G - sum(len(b) for b in blocks), 0); cuts = np.sort(rng.integers(0, free + 1, len(blocks))); out = ['A'] * 3; last = 0
    for c, b in zip(cuts, blocks): out += ['.'] * int(c - last) + b; last = c
    return out + ['.'] * int(free - last) + ['R'] * 4


class Mem(nn.Module):
    def __init__(s, fast, solo):
        super().__init__(); s.fast, s.solo = fast, solo; c = lambda i, o, b=True: nn.Conv2d(i, o, 1, bias=b); mlp = lambda i, o: nn.Sequential(c(i, HID), nn.Tanh(), c(HID, o))
        nin = CH + 3 + {0: 2, 1: 4, 2: 1, 3: 1}[DIR] * CH + (CH if fast else 0)
        # DIR 2 / 3: an uneven lattice (owner, 2026-12-06). The cell hears ONE sum of its neighbours; the links are not labelled, they differ in strength.
        # 2: one fixed strength per side (1, 0.6, 0.35, 0.2), same for every message number; 3: a fixed random strength per side and per message number
        g = torch.tensor([1, 0.6, 0.35, 0.2])[:, None].expand(4, CH) if DIR == 2 else torch.tensor(np.random.default_rng(0).uniform(-1, 1, (4, CH)), dtype=torch.float32)
        s.register_buffer('lat', g.reshape(4, 1, CH, 1, 1).clone()); s.msg, s.upd, s.gate, s.out = mlp(CH, CH), mlp(nin, CH), mlp(nin, CH), mlp(CH, 1)
        if fast: s.msgf, s.pre, s.post = mlp(CH, CH), c(CH, R, False), c(CH, R, False); s.lam = nn.Parameter(torch.tensor(-4.0)); s.eta = nn.Parameter(torch.tensor(0.0))

    def run(s, pats, steps, noise=0.0, cut=False, trace=False):
        """pats: dict kind -> [B, n, n] of +-1; returns recall logits [B, n, n] (mean over the last 2 recall steps) and, if trace, sizes over time"""
        B, n, _ = pats['A'].shape; h = torch.zeros(B, CH, n, n); w = torch.zeros(B, 5, n, n); z0 = torch.zeros(B, 1, n, n); outs = []; tr = []
        for kind in steps:
            x = pats[kind][:, None] if kind in pats and kind != 'P' else z0; sig = torch.cat([x, z0 + (kind in 'AB'), z0 + (kind == 'R')], 1)
            if s.solo: nb = [torch.zeros_like(h)] * {0: 2, 1: 4, 2: 1, 3: 1}[DIR]
            else: ms = torch.stack([torch.roll(s.msg(h), sh, (2, 3)) for sh in SH[1:]], 0); nb = list(ms) if DIR == 1 else [(ms * s.lat).sum(0)] if DIR > 1 else [ms.max(0).values, ms.mean(0)]
            inp = [h, sig] + nb
            if s.fast:
                mf = s.msgf(h); ks = range(1) if s.solo else range(5)
                inp.append(sum(w[:, k:k + 1] * torch.roll(mf, SH[k], (2, 3)) for k in ks) if not cut else torch.zeros_like(h))
            inp = torch.cat(inp, 1); g = torch.sigmoid(s.gate(inp)); h = (1 - g) * h + g * torch.tanh(s.upd(inp))
            if noise: h = h + noise * torch.randn_like(h)
            if kind == 'W': h = torch.zeros_like(h)
            if kind == 'P': h = h * (1 - pats['P'][:, None])
            if s.fast:
                po, pr = torch.tanh(s.post(h)), torch.tanh(s.pre(h)); d = torch.stack([(po * torch.roll(pr, SH[k], (2, 3))).sum(1) for k in range(5)], 1)
                w = (1 - torch.sigmoid(s.lam)) * w + F.softplus(s.eta) * d
            if kind == 'R': outs.append(s.out(h)[:, 0])
            if trace: tr.append((float(h.abs().mean()), float(w.abs().mean())))
        lg = torch.stack(outs[-2:], 0).mean(0)
        return (lg, tr) if trace else lg


def episode(rng, n, B, G, nd, ow, wipe, wipe_last=False, patch=0.0):
    steps = sched(rng, G, nd, ow, wipe, wipe_last, patch > 0); pats = {k: torch.tensor(rng.integers(0, 2, (B, n, n)) * 2.0 - 1, dtype=torch.float32) for k in set(steps) - {'.', 'W', 'R'}}
    if patch: pats['P'] = torch.tensor(rng.random((B, n, n)) < patch, dtype=torch.float32)                                # each cell silenced with chance `patch`
    return steps, pats, pats['B' if ow else 'A']


def test(net, seed=777, n=6, B=200):
    out = {}; conds = dict(plain=(0, 0, 0), distract=(2, 0, 0), overwrite=(1, 1, 0), wipe=(0, 0, 1), wipe_distract=(2, 0, 1))
    with torch.no_grad():
        for G in (20, 80, 320):
            for name, (nd, ow, wp) in conds.items():
                for cut in ((False, True) if net.fast else (False,)):
                    rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt = episode(rng, n, B, G, nd, ow, wp, wipe_last=True)
                    ok = (net.run(pats, steps, noise=0.05, cut=cut) > 0) == (tgt > 0)
                    out[f'{name}_g{G}' + ('_cut' if cut else '')] = dict(bits=float(ok.float().mean()), exact=float(ok.flatten(1).all(1).float().mean()))
        for G in (20, 320):
            for pf in (0.1, 0.25, 0.5):
                rng = np.random.default_rng(seed + G); torch.manual_seed(seed); steps, pats, tgt = episode(rng, n, B, G, 0, 0, 0, wipe_last=True, patch=pf); ok = (net.run(pats, steps, noise=0.05) > 0) == (tgt > 0); hit = pats['P'] > 0
                out[f'patch{int(pf * 100)}_g{G}'] = dict(bits=float(ok.float().mean()), exact=float(ok.flatten(1).all(1).float().mean()), silenced=float(ok[hit].float().mean()), spared=float(ok[~hit].float().mean()))
        rng = np.random.default_rng(seed); steps, pats, tgt = episode(rng, 12, 50, 20, 0, 0, 0); ok = (net.run(pats, steps, noise=0.05) > 0) == (tgt > 0)
        out['plain_g20_n12'] = dict(bits=float(ok.float().mean()), exact=float(ok.flatten(1).all(1).float().mean()))
    return out


def main():
    arm, seed, T = E('ARM', 'act'), int(E('SEED', '1')), int(E('STEPS', '3000')); fast = arm.startswith('fast'); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    net = Mem(fast, arm.endswith('solo')); opt = torch.optim.Adam(net.parameters(), 3e-3); name = f'mem_{arm}_{seed}' + E('TAG', ''); npar = sum(p.numel() for p in net.parameters()); t0 = time.time(); hist = []
    show = ('plain_g20', 'plain_g320', 'distract_g20', 'overwrite_g20', 'wipe_g20', 'patch25_g20', 'patch25_g320'); PATCH = float(E('PATCH', '0'))
    for it in range(T + 1):
        if it % 500 == 0 or it == T:
            r = test(net, B=60) if it < T else test(net); hist.append(dict(step=it, **{k: r[k]['bits'] for k in show}))
            print(f"step {it:5d}  " + '  '.join(f"{k} {r[k]['bits']:.3f}" for k in show) + (f"  fade {float(torch.sigmoid(net.lam)):.4f}" if fast else '') + f"  {time.time() - t0:5.0f}s", flush=True)
        if it == T: break
        steps, pats, tgt = episode(rng, 6, 32, int(rng.integers(8, 41)), int(rng.integers(0, 3)), int(rng.random() < 0.3), int(fast and rng.random() < 0.5), patch=PATCH * (rng.random() < 0.5))
        loss = F.binary_cross_entropy_with_logits(net.run(pats, steps, noise=0.05), (tgt > 0).float())
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == int(T * 0.7):
            for q in opt.param_groups: q['lr'] = 1e-3
    torch.save(dict(state=net.state_dict(), arm=arm, ch=CH, hid=HID, dir=DIR), f'{HERE}/runs/{name}.pt')
    json.dump(dict(config=dict(arm=arm, seed=seed, steps=T, ch=CH, hid=HID, nparams=npar), history=hist, test=r, seconds=time.time() - t0), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name} ({npar} numbers), bits right / whole pattern right: " + '  '.join(f"{k}: {v['bits']:.1%}/{v['exact']:.0%}" for k, v in r.items()), flush=True)


if __name__ == '__main__':
    main()
