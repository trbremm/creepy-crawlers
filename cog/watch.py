"""School 2c: a watcher network reads a counting network's activity. Usage: python watch.py COUNTER SEED  (lat1, lat8, gru, rand, lat8_wrong)"""
import sys, json, math, time, numpy as np, torch, torch.nn as nn, corr
torch.set_num_threads(1)
H = torch.tensor([2., 4., 8., 16., 32.])


def lattice(poke, K, shift=None):   # B, T -> B, T, 10*K : cos/sin of hands; each poke restarts the next slot at zero phase
    B, T = poke.shape; ph = torch.zeros(B, K, 5); slot = torch.zeros(B, dtype=torch.long); on = torch.zeros(B, K, 1); out = []
    for t in range(T):
        ph = ph + 2 * math.pi / H
        p = poke[:, t] > 0; idx = torch.nonzero(p)[:, 0]
        ph[idx, slot[idx]] = 0; on[idx, slot[idx]] = 1; slot[idx] = (slot[idx] + 1) % K
        q = ph if shift is None else ph + 2 * math.pi * shift[:, None, None] / H
        out.append((torch.cat([q.cos(), q.sin()], -1) * on).reshape(B, -1))
    return torch.stack(out, 1)


class CountGRU(nn.Module):
    def __init__(s): super().__init__(); s.r = nn.GRU(1, 24, batch_first=True); s.o = nn.Linear(24, 1)
    def forward(s, p): h = s.r(p[..., None])[0]; return h, s.o(h)[..., 0]


def train_counter(seed):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); c = CountGRU(); opt = torch.optim.Adam(c.parameters(), 3e-3)
    for it in range(2000):
        p = (rng.random((256, 60)) < corr.RATE).astype(np.float32); tgt = np.zeros_like(p); e = np.full(256, 40.0)
        for t in range(60): e = np.where(p[:, t] > 0, 0, np.minimum(e + 1, 40)); tgt[:, t] = e / 40
        _, y = c(torch.tensor(p)); loss = ((y - torch.tensor(tgt)) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    return c, float(loss) ** 0.5 * 40


class Watcher(nn.Module):
    def __init__(s, n): super().__init__(); s.r = nn.GRU(n + 2, 16, batch_first=True); s.o = nn.Linear(16, 1)
    def forward(s, act, fl): return s.o(s.r(torch.cat([act, fl], -1))[0][:, -1])[:, 0]


if __name__ == '__main__':
    kind, seed = sys.argv[1], int(sys.argv[2]); torch.manual_seed(seed); rng = np.random.default_rng(seed); out = dict(counter=kind, seed=seed); t0 = time.time()
    base = kind.replace('_wrong', '').replace('_shift', ''); SHIFT = kind.endswith('_shift')
    if base in ('gru', 'rand'):
        if base == 'gru': cnt, rmse = train_counter(seed); out['counter error (steps)'] = round(rmse, 2)
        else: torch.manual_seed(1000 + seed); cnt = CountGRU()
        for p in cnt.parameters(): p.requires_grad_(False)
        counter = lambda poke: cnt(poke)[0]; n = 24
    else:
        K = 1 if base.startswith('lat1') else 8; n = 10 * K
        counter = lambda poke, sh=None: lattice(poke, K, sh)
    wrong = kind.endswith('_wrong')
    def act_of(x, train=False):
        a = counter(x[:, :, 0], torch.randint(0, 64, (x.shape[0],)).float()) if (train and SHIFT) else counter(x[:, :, 0])
        return a[torch.randperm(a.shape[0])] if wrong else a
    w = Watcher(n); opt = torch.optim.Adam(w.parameters(), 3e-3); lossf = nn.BCEWithLogitsLoss()
    for it in range(1500):
        x, y = corr.batch(rng, 128); x = torch.tensor(x)
        with torch.no_grad(): a = act_of(x, True)
        loss = lossf(w(a, x[:, :, 1:]), torch.tensor(y)); opt.zero_grad(); loss.backward(); opt.step()
        if it == 1000: opt.param_groups[0]['lr'] = 1e-3
    tests = {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160), 'weak link 60%': dict(link=0.6)}
    trng = np.random.default_rng(4242)
    with torch.no_grad():
        for name, kw in tests.items():
            x, y = corr.batch(trng, 1000, **kw); x = torch.tensor(x); out[name] = round(float(((w(act_of(x), x[:, :, 1:]) > 0).float() == torch.tensor(y)).float().mean()), 3)
    out['secs'] = round(time.time() - t0); print(json.dumps(out), flush=True); json.dump(out, open(f'res_watch_{kind}_{seed}.json', 'w'))
