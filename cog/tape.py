"""School 2e: geometry. A tape (or rings) of cells sharing one learned rule. Usage: python tape.py KIND SEED (tape, tape_untied, tape_shuf, rings)"""
import sys, json, time, numpy as np, torch, torch.nn as nn, corr
torch.set_num_threads(1)
import os
LEAK = os.environ.get('LEAK') == '1'
INIT2, INITR = (1.0, 1.0) if LEAK else (0.1, 0.3)   # v4: bigger starting weights so the two channels differ at the start
LB, D, HID = 64, 4, 12
RINGS = (2, 4, 8, 16, 32)


class Volume(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.nonb = kind.endswith('_nonb'); kind = kind.replace('_nonb', ''); s.kind = kind; ncell = sum(RINGS) if kind == 'rings' else LB; s.ncell = ncell
        G = ncell if kind == 'tape_untied' else 1; nin = 2 + 3 * D
        s.W1 = nn.Parameter(torch.randn(G, nin, HID) * 0.3); s.b1 = nn.Parameter(torch.zeros(G, HID))
        s.W2 = nn.Parameter(torch.randn(G, HID, D) * INIT2); s.b2 = nn.Parameter(torch.zeros(G, D))
        s.ro = nn.Parameter(torch.randn(G, D) * INITR); s.rb = nn.Parameter(torch.zeros(G))
        if kind == 'rings':   # neighbour indices inside each ring (wrapping)
            l, r, off = [], [], 0
            for P in RINGS: idx = np.arange(P); l += list(off + (idx - 1) % P); r += list(off + (idx + 1) % P); off += P
            s.register_buffer('L', torch.tensor(l)); s.register_buffer('R', torch.tensor(r))
    def cells_of(s, belt):   # belt: B, LB (age 0..LB-1) -> B, ncell
        if s.kind != 'rings': return belt
        out = []
        for P in RINGS: out.append(torch.stack([belt[:, j::P].sum(1) for j in range(P)], 1))
        return torch.cat(out, 1)
    def score(s, poke, fl):   # poke, fl: B, T  ->  B
        B, T = poke.shape; st = torch.zeros(B, s.ncell, D); hist = torch.zeros(B, T + LB)
        if s.kind == 'rings': ring_age = None
        for t in range(T):
            hist = torch.roll(hist, 1, 1) * (0.98 if (LEAK and s.kind == 'rings') else 1.0); hist[:, 0] = poke[:, t]
            if s.kind == 'rings':   # rings keep all history (age mod P), so build cells from the full history
                full = hist[:, :t + 1]; out = []
                for P in RINGS:
                    pad = (-full.shape[1]) % P; f = torch.cat([full, torch.zeros(B, pad)], 1)
                    out.append(f.reshape(B, -1, P).sum(1))
                here = torch.cat(out, 1)
            else: here = hist[:, :LB]
            if s.kind == 'tape': pass
            if s.kind != 'rings':
                left = torch.cat([torch.zeros(B, 1, D), st[:, :-1]], 1); right = torch.cat([st[:, 1:], torch.zeros(B, 1, D)], 1)
            else: left, right = st[:, s.L], st[:, s.R]
            if s.nonb: left, right = left * 0, right * 0   # no neighbour links: every cell strictly alike
            x = torch.cat([here[..., None], fl[:, t, None, None].expand(B, s.ncell, 1), st, left, right], -1)   # B, C, nin
            h = torch.tanh(torch.einsum('bci,cih->bch', x, s.W1.expand(s.ncell, -1, -1)) + s.b1.expand(s.ncell, -1))
            upd = torch.einsum('bch,chd->bcd', h, s.W2.expand(s.ncell, -1, -1)) + s.b2.expand(s.ncell, -1)
            st = (0.98 * st + 0.02 * upd) if LEAK else st + 0.1 * upd
        if not LEAK: st = st * (60.0 / T)   # per 60 steps, so longer episodes are read on the same scale
        r = (st * s.ro.expand(s.ncell, -1)).sum(-1) + s.rb.expand(s.ncell)                                       # B, C
        if s.kind == 'rings':
            out, off = 0, 0
            for P in RINGS: out = out + torch.logsumexp(r[:, off:off + P], 1); off += P
            return out
        return torch.logsumexp(r, 1)   # a soft 'strongest cell', so every cell gets a learning signal
    def forward(s, x, shuffle=False):
        poke = x[:, :, 0]
        if shuffle: poke = torch.stack([p[torch.randperm(len(p))] for p in poke])
        return s.score(poke, x[:, :, 1]) - s.score(poke, x[:, :, 2])


if __name__ == '__main__':
    kind, seed = sys.argv[1], int(sys.argv[2]); MIX = kind.endswith('_mix'); kind = kind.replace('_mix', ''); torch.manual_seed(seed); rng = np.random.default_rng(seed); t0 = time.time()
    shuf = kind.startswith('tape_shuf'); net = Volume(kind.replace('tape_shuf', 'tape')); opt = torch.optim.Adam(net.parameters(), 1e-2); lossf = nn.BCEWithLogitsLoss()
    for it in range(1500 if LEAK else 600):
        T = int(rng.choice([60, 100, 160])) if MIX else 60
        x, y = corr.batch(rng, 64, T=T); loss = lossf(net(torch.tensor(x), shuf), torch.tensor(y)); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if it == (1100 if LEAK else 400): opt.param_groups[0]['lr'] = 3e-3
    out = dict(kind=kind + ('_mix' if MIX else ''), seed=seed, params=sum(p.numel() for p in net.parameters()))
    tests = {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160), 'weak link 60%': dict(link=0.6), 'diag: delay 2-8 (160 steps)': dict(T=160), 'diag: delay 20-30': dict(dmin=20, dmax=30), 'diag: delay 30-40 (100 steps)': dict(dmin=30, dmax=40, T=100), 'diag: delay 40-60 (100 steps)': dict(dmin=40, dmax=60, T=100)}
    trng = np.random.default_rng(4242)
    with torch.no_grad():
        for name, kw in tests.items():
            x, y = corr.batch(trng, 600, **kw); out[name] = round(float(((net(torch.tensor(x), shuf) > 0).float() == torch.tensor(y)).float().mean()), 3)
    out['secs'] = round(time.time() - t0); print(json.dumps(out), flush=True); json.dump(out, open(f'res_tape_{"v4fix_" if LEAK else ""}{kind}{"_mix" if MIX else ""}_{seed}.json', 'w'))
