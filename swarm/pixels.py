"""The 'raw video' route: no tracking. The flock is rendered as a 48x48 density image; a shared-rule volume
(same weights under every pixel, 3x3x3 links, as in the hidden-rule test) sees frames t-1 and t and predicts frame t+1.
Usage: python pixels.py SEED"""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
import sim
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
sim.R_REP, sim.R_ORI, sim.R_ATT, sim.NOISE = 0.6, 3.0, 6.0, 0.08
N, L, G = 100, 30.0, 48


def render(P, Lw=L, g=G):
    """P (F,n,2) -> (F,g,g) bilinear splat, unit mass per agent."""
    F = len(P); img = np.zeros((F, g, g), np.float32); x = P / Lw * g - 0.5
    i0 = np.floor(x).astype(int); fr = x - i0
    for di in (0, 1):
        for dj in (0, 1):
            w = (fr[..., 0] if di else 1 - fr[..., 0]) * (fr[..., 1] if dj else 1 - fr[..., 1])
            ii, jj = (i0[..., 0] + di) % g, (i0[..., 1] + dj) % g
            for f in range(F): np.add.at(img[f], (jj[f], ii[f]), w[f])
    return img


class PixVol(nn.Module):
    def __init__(self, D=12, T=10):
        super().__init__(); self.D, self.T = D, T
        band = (torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1
        self.register_buffer('band', band[:, :, None, None].float())
        self.K = nn.Parameter(torch.randn(D, D, 3, 3) * 0.2)
        self.win = nn.Parameter(torch.randn(2, 3, 3) * 0.3); self.b = nn.Parameter(torch.zeros(D, 1, 1))
        self.wo = nn.Parameter(torch.randn(D) * 0.1); self.bo = nn.Parameter(torch.zeros(1))

    def forward(self, prev, cur):  # (B,g,g) each -> next (B,g,g)
        B, g = cur.shape[0], cur.shape[1]
        inp = Fn.conv2d(Fn.pad(torch.stack([prev, cur], 1), (1, 1, 1, 1), mode='circular'), self.win[None])  # drive layer 0
        x = cur.new_zeros(B, self.D, g, g); K = self.K * self.band
        for _ in range(self.T):
            pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K)
            pre[:, :1] += inp
            x = torch.tanh(pre + self.b)
        return cur + torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo  # predicts the change


def data(runs, steps, seed):
    rng = np.random.default_rng(seed); I = []
    for r in range(runs):
        p, _, _ = sim.run(N, L, steps, rng); I.append(render(p))
    return I


if __name__ == '__main__':
    seed = int(sys.argv[1]); steps = int(os.environ.get('STEPS', '4000'))
    t0 = time.time(); I = [torch.tensor(a) for a in data(30, 300, seed)]
    torch.manual_seed(seed); m = PixVol(); opt = torch.optim.Adam(m.parameters(), 3e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); rng = np.random.default_rng(seed)
    for it in range(steps):
        r = rng.integers(0, len(I), 16); t = rng.integers(1, I[0].shape[0] - 1, 16)
        prev = torch.stack([I[a][b - 1] for a, b in zip(r, t)]); cur = torch.stack([I[a][b] for a, b in zip(r, t)]); nxt = torch.stack([I[a][b + 1] for a, b in zip(r, t)])
        loss = ((m(prev, cur) - nxt) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    torch.save(m.state_dict(), f'pix_{seed}.pt')
    # one-step error vs simple baselines, on fresh flocks
    T = torch.tensor(data(2, 300, 99)[1])
    with torch.no_grad():
        pr = m(T[:-2], T[1:-1])
    e = lambda a: float(((a - T[2:]) ** 2).mean())
    out = dict(seed=seed, secs=round(time.time() - t0), net=e(pr), copy=e(T[1:-1]), extrap=e(2 * T[1:-1] - T[:-2]))
    # running alone for 200 steps from a real start: sharpness (share of mass in the brightest 10% of pixels), mass drift
    with torch.no_grad():
        a, b = T[100:101], T[101:102]; sharp = []; frames = []
        for s in range(200):
            a, b = b, m(a, b).clamp(min=0)
            sharp.append(float(b.sum() ** 2 / (b ** 2).sum())); frames.append(b[0].numpy().copy())
    occ = lambda v: float(v.sum() ** 2 / (v ** 2).sum())
    out.update(occ_true=float(np.mean([occ(T[k]) for k in range(100, 300, 10)])), occ_1=sharp[0], occ_10=sharp[9], occ_50=sharp[49], occ_200=sharp[-1], mass_200=float(b.sum() / T[101].sum()))
    np.save(f'pix_alone_{seed}.npy', np.array(frames[::5])); np.save(f'pix_true_{seed}.npy', T[100:300:5].numpy())
    print(json.dumps(out), flush=True)
