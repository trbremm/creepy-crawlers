"""School 3a: train a conveyor with one shared local rule. Usage: python conveyor.py NOISE SEED"""
import sys, json, time, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1); D = 4
class Conv(nn.Module):
    def __init__(s): super().__init__(); s.f = nn.Sequential(nn.Linear(2 * D, 16), nn.Tanh(), nn.Linear(16, D), nn.Tanh()); s.r = nn.Linear(D, 1)
    def run(s, poke, N, noise):   # poke: B, T -> logits B, T, N
        B, T = poke.shape; st = torch.zeros(B, N, D); outs = []
        for t in range(T):
            left = torch.cat([torch.cat([poke[:, t, None, None], torch.zeros(B, 1, D - 1)], -1), st[:, :-1]], 1)
            st = s.f(torch.cat([st, left], -1))
            if noise: st = st + noise * torch.randn_like(st)
            outs.append(s.r(st)[..., 0])
        return torch.stack(outs, 1)
def target(poke, N):   # B, T, N: poke at t - i (cell i is i+1 hops from the input: holds poke at t - i)
    B, T = poke.shape; y = torch.zeros(B, T, N); valid = torch.zeros(T, N, dtype=torch.bool)
    for i in range(N):
        y[:, i:, i] = poke[:, :T - i]; valid[i:, i] = True
    return y, valid
def bal(logit, y, valid, i):
    p = logit[:, :, i][:, valid[:, i]] > 0; t = y[:, :, i][:, valid[:, i]] > 0.5
    return 0.5 * (float((p & t).sum() / max(1, t.sum())) + float((~p & ~t).sum() / max(1, (~t).sum())))
if __name__ == '__main__':
    noise, seed = float(sys.argv[1]), int(sys.argv[2]); torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Conv()
    opt = torch.optim.Adam(net.parameters(), 3e-3); t0 = time.time(); pw = torch.tensor(9.0)
    for N, steps in ((8, 400), (16, 300), (32, 300), (64, 300)):
        for it in range(steps):
            poke = torch.tensor((rng.random((32, N + 12)) < 0.1).astype(np.float32)); y, valid = target(poke, N)
            lg = net.run(poke, N, noise); loss = nn.functional.binary_cross_entropy_with_logits(lg[:, valid], y[:, valid], pos_weight=pw)
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
    out = dict(train_noise=noise, seed=seed, params=sum(p.numel() for p in net.parameters()))
    trng = np.random.default_rng(777)
    with torch.no_grad():
        poke = torch.tensor((trng.random((200, 160)) < 0.1).astype(np.float32)); y, valid = target(poke, 129)
        for tn in (0.0, 0.1, 0.3):
            lg = net.run(poke, 129, tn); out[f'test noise {tn}'] = {f'cell {i}': round(bal(lg, y, valid, i), 3) for i in (8, 32, 64, 128)}
    out['secs'] = round(time.time() - t0); print(json.dumps(out), flush=True); json.dump(out, open(f'res_conveyor_{noise}_{seed}.json', 'w'))
