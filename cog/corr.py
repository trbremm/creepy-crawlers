"""School 2: correlate in time. Which of two flash channels is caused by my own pokes (after a delay)?
Usage: python corr.py LOBE SEED   (LOBE in gru, gru_nopoke, lattice, lattice_shuf)
LATTICE: the poke stream drives periodic hands (phasors) of periods 2..32 (x2); each flash collects the hands' phases; a channel caused at
a fixed delay adds up coherently. One small readout is shared by every hand (same rule at every scale)."""
import sys, json, time, math, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
RATE, NOISE = 0.1, 0.02


def batch(rng, B, T=60, dmin=2, dmax=8, link=0.9):
    poke = (rng.random((B, T)) < RATE).astype(np.float32)
    d = rng.integers(dmin, dmax + 1, B)
    ghost = np.stack([rng.permutation(p) for p in poke])            # someone else's hidden pokes: my poke train shuffled in time (same count),
    mine = np.zeros((B, T), np.float32); other = np.zeros((B, T), np.float32)   # so counts and timing statistics match (no count shortcut)
    for b in range(B):
        for src, dst in ((poke, mine), (ghost, other)):
            idx = np.nonzero(src[b])[0] + d[b]; idx = idx[(idx < T) & (rng.random(len(idx)) < link)]; dst[b, idx] = 1
    mine = np.maximum(mine, rng.random((B, T)) < NOISE); other = np.maximum(other, rng.random((B, T)) < NOISE)
    lab = rng.random(B) < 0.5                                     # True: channel A is mine
    A = np.where(lab[:, None], mine, other); Bc = np.where(lab[:, None], other, mine)
    return np.stack([poke, A, Bc], -1).astype(np.float32), lab.astype(np.float32)


class GRU(nn.Module):
    def __init__(s, nopoke=False): super().__init__(); s.np = nopoke; s.r = nn.GRU(3, 24, batch_first=True); s.o = nn.Linear(24, 1)
    def forward(s, x, hands=None):
        if s.np: x = x.clone(); x[:, :, 0] = 0
        return s.o(s.r(x)[0][:, -1])[:, 0]


class Lattice(nn.Module):
    def __init__(s, shuffle=False): super().__init__(); s.shuf = shuffle; s.f = nn.Sequential(nn.Linear(3, 6), nn.Tanh(), nn.Linear(6, 1))
    def forward(s, x, hands=(2, 4, 8, 16, 32)):
        poke = x[:, :, 0]
        if s.shuf: poke = torch.stack([p[torch.randperm(len(p))] for p in poke])   # same pokes, wrong times (leak control)
        Bn, T = poke.shape; P = torch.tensor(hands, dtype=torch.float32)
        rot = torch.exp(1j * 2 * math.pi / P) * torch.exp(-1 / (2 * P))       # one step: turn the hand, and leak a little
        z = torch.zeros(Bn, len(hands), dtype=torch.complex64); acc = torch.zeros(Bn, 2, len(hands), dtype=torch.complex64)
        pw = torch.zeros(Bn, 2, len(hands)); n = torch.zeros(Bn, 2, 1)
        for t in range(T):
            z = z * rot + poke[:, t:t + 1]
            fl = x[:, t, 1:3, None]                                              # B, 2, 1
            acc = acc + fl * z[:, None]; pw = pw + fl * z[:, None].abs() ** 2; n = n + fl
        coh = acc.abs() / (pw.sqrt() + 1e-3)                                    # ~ sqrt(N) if in step, ~ 1 if not
        feat = torch.stack([coh, coh / (n + 1).sqrt(), torch.log1p(n).expand_as(coh)], -1)   # B, 2, H, 3
        sc = s.f(feat)[..., 0].sum(-1)                                          # the same rule for every hand, summed
        return sc[:, 0] - sc[:, 1]


def make(lobe): return {'gru': lambda: GRU(), 'gru_nopoke': lambda: GRU(True), 'lattice': lambda: Lattice(), 'lattice_shuf': lambda: Lattice(True)}[lobe]()


if __name__ == '__main__':
    lobe, seed = sys.argv[1], int(sys.argv[2]); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    net = make(lobe); opt = torch.optim.Adam(net.parameters(), 3e-3); lossf = nn.BCEWithLogitsLoss(); t0 = time.time()
    steps = 3000 if lobe.startswith('gru') else 600
    for it in range(steps):
        x, y = batch(rng, 256); loss = lossf(net(torch.tensor(x)), torch.tensor(y)); opt.zero_grad(); loss.backward(); opt.step()
        if it == int(steps * 0.7): opt.param_groups[0]['lr'] = 1e-3
    out = dict(lobe=lobe, seed=seed, params=sum(p.numel() for p in net.parameters()), secs=round(time.time() - t0))
    tests = {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160),
             'weak link 60%': dict(link=0.6)}
    trng = np.random.default_rng(4242)
    with torch.no_grad():
        for name, kw in tests.items():
            x, y = batch(trng, 2000, **kw); acc = float(((net(torch.tensor(x)) > 0).float() == torch.tensor(y)).float().mean()); out[name] = round(acc, 3)
            if lobe.startswith('lattice') and '40-60' in name:
                acc2 = float(((net(torch.tensor(x), hands=(2, 4, 8, 16, 32, 64)) > 0).float() == torch.tensor(y)).float().mean()); out[name + ' +64 hand'] = round(acc2, 3)
    print(json.dumps(out)); json.dump(out, open(f'res_corr_{lobe}_{seed}.json', 'w')); torch.save(net.state_dict(), f'net_corr_{lobe}_{seed}.pt')
