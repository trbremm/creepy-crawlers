"""School 1: extrapolate. Predict a dot's position 0.5 s (10 steps) ahead from what it has seen so far.
Usage: python extrap.py LOBE SEED   (LOBE in gru_abs, win_abs, win_rel, now)"""
import sys, json, time, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
DT, AHEAD, T = 0.05, 10, 40


def batch(rng, B, shift=0.0, vmax=1.0, gmin=0.5, gmax=1.5, fall_share=0.5, T=T):
    p0 = rng.uniform(-1, 1, (B, 2)) + shift
    v = rng.uniform(-vmax, vmax, (B, 2))
    g = np.where(rng.random(B) < fall_share, rng.uniform(gmin, gmax, B), 0.0)
    t = np.arange(T + AHEAD) * DT
    x = p0[:, None, 0] + v[:, None, 0] * t
    y = p0[:, None, 1] + v[:, None, 1] * t - 0.5 * g[:, None] * t ** 2
    P = np.stack([x, y], -1)                                       # B, T+AHEAD, 2
    obs = P[:, :T] + rng.normal(0, 0.002, (B, T, 2))
    return obs.astype(np.float32), P[:, AHEAD:AHEAD + T].astype(np.float32), g


class GRUabs(nn.Module):
    def __init__(s): super().__init__(); s.r = nn.GRU(2, 24, batch_first=True); s.o = nn.Linear(24, 2)
    def forward(s, x): return s.o(s.r(x)[0])


class Win(nn.Module):   # an MLP on the last K frames
    def __init__(s, K, rel): super().__init__(); s.K, s.rel = K, rel; s.f = nn.Sequential(nn.Linear(2 * K, 24), nn.Tanh(), nn.Linear(24, 24), nn.Tanh(), nn.Linear(24, 2))
    def forward(s, x):
        pad = torch.cat([x[:, :1].repeat(1, s.K - 1, 1), x], 1)
        W = pad.unfold(1, s.K, 1).permute(0, 1, 3, 2)               # B, T, K, 2
        if s.rel: cur = W[:, :, -1:]; return cur[:, :, 0] + s.f(((W - cur) * 10).flatten(2)) / 10 * 3   # displacement, rescaled
        return s.f(W.flatten(2))


def make(lobe):
    return {'gru_abs': GRUabs, 'win_abs': lambda: Win(3, False), 'win_rel': lambda: Win(3, True), 'now': lambda: Win(1, False)}[lobe]()


def err(pred, tgt, skip=5): return float(torch.linalg.norm(pred[:, skip:] - tgt[:, skip:], dim=-1).mean())


def rules(obs, tgt):
    o = torch.tensor(obs); t = torch.tensor(tgt)
    stay = err(o, t)
    v = torch.cat([o[:, :1] * 0, o[:, 1:] - o[:, :-1]], 1); cv = err(o + v * AHEAD, t)
    return stay, cv


if __name__ == '__main__':
    lobe, seed = sys.argv[1], int(sys.argv[2]); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    net = make(lobe); opt = torch.optim.Adam(net.parameters(), 3e-3); t0 = time.time()
    for it in range(4000):
        o, y, _ = batch(rng, 128); loss = ((net(torch.tensor(o)) - torch.tensor(y)) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
        if it == 2500: opt.param_groups[0]['lr'] = 1e-3
    trng = np.random.default_rng(999); out = dict(lobe=lobe, seed=seed, params=sum(p.numel() for p in net.parameters()), secs=round(time.time() - t0))
    tests = {'in range: steady': dict(fall_share=0.0), 'in range: falls': dict(fall_share=1.0), 'far away (+3)': dict(shift=3.0),
             'gravity 2.5': dict(fall_share=1.0, gmin=2.5, gmax=2.5), 'speed 2': dict(vmax=2.0), 'longer (80 steps)': dict(T=80)}
    with torch.no_grad():
        for name, kw in tests.items():
            o, y, _ = batch(trng, 2000, **kw); stay, cv = rules(o, y)
            out[name] = dict(lobe=round(err(net(torch.tensor(o)), torch.tensor(y)), 4), stay=round(stay, 4), const_vel=round(cv, 4))
    print(json.dumps(out)); json.dump(out, open(f'res_extrap_{lobe}_{seed}.json', 'w'))
