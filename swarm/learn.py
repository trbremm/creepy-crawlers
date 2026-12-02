"""Learn the hidden flocking rule from tracked positions with one shared per-agent network.
Every agent uses the same net. For each neighbour within RC it sees (x, y in its own frame, relative heading cos/sin, distance),
maps each through phi, sums, and psi gives the mean and spread of its next turn."""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn
import sim
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
sim.R_REP, sim.R_ORI, sim.R_ATT, sim.NOISE = 0.6, 3.0, 6.0, 0.08
N, L, RC = 100, 30.0, 8.0


MIXL = os.environ.get('MIXL', '0') == '1'


def make_data(runs, steps, seed, mix=False):
    rng = np.random.default_rng(seed); P, TH, TU, LL = [], [], [], []
    for r in range(runs):
        Lr = [30.0, 45.0, 60.0][r % 3] if mix else L
        p, th, tu = sim.run(N, Lr, steps, rng)
        P.append(p); TH.append(th); TU.append(tu); LL.append(np.full(len(p), Lr))
    out = np.concatenate(P), np.concatenate(TH), np.concatenate(TU)
    return out + (np.concatenate(LL),) if mix else out


def pair_feats(pos, th, L, rc=RC):
    """pos (F,n,2), th (F,n) torch -> feats (F,n,n,5), mask (F,n,n)"""
    if torch.is_tensor(L): L = L.view(-1, 1, 1, 1)
    d = pos[:, None] - pos[:, :, None]; d = (d + L / 2) % L - L / 2
    c, s = torch.cos(th)[..., None], torch.sin(th)[..., None]
    fx = c * d[..., 0] + s * d[..., 1]; fy = -s * d[..., 0] + c * d[..., 1]
    r = torch.sqrt(fx ** 2 + fy ** 2 + 1e-9)
    dth = th[:, None, :] - th[:, :, None]
    f = torch.stack([fx / 3, fy / 3, torch.cos(dth), torch.sin(dth), r / 3], -1)
    n = pos.shape[1]; eye = torch.eye(n, dtype=torch.bool)[None]
    return f, (r < rc) & ~eye


class Rule(nn.Module):
    def __init__(self, H=int(os.environ.get('H', '64')), pool=os.environ.get('POOL', 'sum')):
        super().__init__(); self.pool = pool
        self.phi = nn.Sequential(nn.Linear(5, H), nn.SiLU(), nn.Linear(H, H), nn.SiLU(), nn.Linear(H, H))
        k = 3 if pool == 'multi' else 1
        self.psi = nn.Sequential(nn.Linear(k * H + (k > 1), H), nn.SiLU(), nn.Linear(H, H), nn.SiLU(), nn.Linear(H, 2))

    def forward(self, pos, th, L):
        f, m = pair_feats(pos, th, L)
        e = self.phi(f); mm = m[..., None]
        z = (e * mm).sum(2)
        if self.pool == 'multi':
            cnt = mm.sum(2)
            z = torch.cat([z / 10, z / cnt.clamp(min=1), torch.where(mm, e, torch.full_like(e, -1e4)).max(2).values.clamp(min=-10), torch.log1p(cnt)], -1)
        o = self.psi(z)
        return o[..., 0], o[..., 1].clamp(-5, 1)


def train(seed, steps=6000, bs=16, runs=30, rsteps=300):
    t0 = time.time()
    if MIXL: P, TH, TU, LL = make_data(runs, rsteps, seed, mix=True)
    else: P, TH, TU = make_data(runs, rsteps, seed); LL = np.full(len(P), L)
    P, TH, TU, LL = (torch.tensor(a, dtype=torch.float32) for a in (P, TH, TU, LL))
    torch.manual_seed(seed); m = Rule(); opt = torch.optim.Adam(m.parameters(), 2e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    g = torch.Generator().manual_seed(seed)
    for it in range(steps):
        idx = torch.randint(0, len(P), (bs,), generator=g)
        mu, ls = m(P[idx], TH[idx], LL[idx])
        loss = (ls + 0.5 * ((TU[idx] - mu) / ls.exp()) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if it % 1000 == 0: print(it, float(loss), flush=True)
    return m, time.time() - t0


@torch.no_grad()
def rule_error(m, seed=99):
    """RMS gap (degrees) between the learned mean turn and the true noise-free turn, on fresh flocks."""
    P, TH, _ = make_data(4, 300, seed)
    errs, sds = [], []
    for k in range(0, len(P), 25):
        true = sim.desired_turn(P[k], TH[k], L, noise=False)
        mu, ls = m(torch.tensor(P[k:k + 1], dtype=torch.float32), torch.tensor(TH[k:k + 1], dtype=torch.float32), L)
        errs.append((mu[0].numpy() - true) ** 2); sds.append(ls.exp()[0].numpy())
    return float(np.degrees(np.sqrt(np.mean(errs)))), float(np.degrees(np.mean(sds)))


@torch.no_grad()
def run_alone(m, n, Lw, steps, seed, burn=300):
    rng = np.random.default_rng(seed); g = torch.Generator().manual_seed(seed)
    pos = torch.tensor(rng.random((n, 2)) * Lw, dtype=torch.float32); th = torch.tensor(rng.uniform(-np.pi, np.pi, n), dtype=torch.float32)
    P, TH = [], []
    for s in range(burn + steps):
        mu, ls = m(pos[None], th[None], Lw)
        t = mu[0] + ls.exp()[0] * torch.randn(n, generator=g)
        if s >= burn: P.append(pos.numpy().copy()); TH.append(th.numpy().copy())
        th = (th + t + np.pi) % (2 * np.pi) - np.pi
        pos = (pos + sim.SPEED * torch.stack([torch.cos(th), torch.sin(th)], 1)) % Lw
    return np.array(P), np.array(TH)


if __name__ == '__main__':
    seed = int(sys.argv[1])
    m, secs = train(seed, steps=int(os.environ.get('STEPS', '6000')))
    tag = os.environ.get('TAG', ''); torch.save(m.state_dict(), f'rule{tag}_{seed}.pt')
    re, sd = rule_error(m)
    out = dict(tag=os.environ.get('TAG', ''), pool=m.pool, seed=seed, secs=round(secs), rule_err_deg=re, learned_noise_deg=sd, true_noise_deg=float(np.degrees(sim.NOISE)))
    for n, Lw in [(100, 30.0), (400, 60.0)]:
        P, TH = run_alone(m, n, Lw, 300, seed + 7)
        Pt, THt, _ = sim.run(n, Lw, 300, np.random.default_rng(seed + 7), burn=300)
        out[f'net_{n}'] = sim.stats(P, TH, Lw); out[f'true_{n}'] = sim.stats(Pt, THt, Lw)
    print(json.dumps(out), flush=True)
