"""Harder demon: hold a MAP of entropy targets. Cells belong to a calm region (target HC bits/cell) or a churning region
(target HH). Region entropy = entropy of the 2x2 patches anchored in that region. Budget as in demon.py: the coarse entropy
Life erases on the whole board goes into one bank (x ETA), each flip costs 1 bit. Score: mean over the two regions of
|h_region - target|, rounds 50-300.
Players: none | thermo (random births, only in regions below target) | thermo2 (also random deaths in regions above target,
budget split by deficit) | vol (tied volume; also sees the target map and its region's error per cell).
Train maps: random stripes (vertical/horizontal, width 4/8/16, random phase, random which band is calm).
Test maps: stripes8 (vertical, width 8), checker (8x8 squares), disk (calm disk of radius size/4 in a churning sea).
Usage: python demon2.py eval PLAYER | python demon2.py train SEED      Env: HC (0.3), HH (0.75), ETA (1.0), CKPT"""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from ca import Vol, ca_step
from demon import patch_probs, nbrs, SIM
torch.set_num_threads(1)
HC, HH, ETA = float(os.environ.get('HC', 0.3)), float(os.environ.get('HH', 0.75)), float(os.environ.get('ETA', 1.0))


def make_map(kind, size, rng=None):
    y, x = np.mgrid[:size, :size]
    if kind == 'stripes8': return (x // 8) % 2
    if kind == 'checker': return ((x // 8) + (y // 8)) % 2
    if kind == 'disk': return (((x - size / 2) ** 2 + (y - size / 2) ** 2) > (size / 4) ** 2).astype(int)
    w = rng.choice([4, 8, 16]); ph = rng.integers(w * 2); c = x if rng.random() < 0.5 else y
    m = ((c + ph) // w) % 2
    return m if rng.random() < 0.5 else 1 - m  # 1 = churn, 0 = calm


def region_h(b, R):
    """b (B,H,W) torch in [0,1]; R (B,H,W) 0/1 churn mask. Returns (B,2): entropy (bits/cell) of patches anchored in calm, churn."""
    c = [b, torch.roll(b, -1, 2), torch.roll(b, -1, 1), torch.roll(b, (-1, -1), (1, 2))]; out = []
    for reg in (1 - R, R):
        n = reg.sum((1, 2)).clamp_min(1); ps = []
        for k in range(16):
            p = torch.ones_like(b)
            for i in range(4): p = p * (c[i] if (k >> i) & 1 else 1 - c[i])
            ps.append((p * reg).sum((1, 2)) / n)
        P = torch.stack(ps, 1); out.append(-(P * torch.log2(P.clamp_min(1e-12))).sum(1) / 4)
    return torch.stack(out, 1)


def total_S(b):
    p = patch_probs(b); return -(p * torch.log2(p.clamp_min(1e-12))).sum(1) / 4 * b.shape[1] * b.shape[2]


class Player2(nn.Module):
    def __init__(self, D=8, T=5):
        super().__init__(); self.D, self.T = D, T
        band = (torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1
        self.register_buffer('band', band[:, :, None, None].float())
        self.K = nn.Parameter(torch.randn(D, D, 3, 3) * 0.3); self.b = nn.Parameter(torch.zeros(D, 1, 1))
        self.win = nn.Parameter(torch.randn(4) * 0.5)  # board, region error at the cell, bank, target map
        self.wo = nn.Parameter(torch.randn(D) * 0.3); self.bo = nn.Parameter(torch.zeros(1))

    def forward(self, s, errmap, bank, R):
        B, H, W = s.shape; x = s.new_zeros(B, self.D, H, W); K = self.K * self.band
        drive = (self.win[0] * (2 * s - 1) + self.win[1] * errmap * 5 + (self.win[2] * torch.log1p(bank.clamp_min(0)) / 3)[:, None, None]
                 + self.win[3] * (2 * R - 1))
        for _ in range(self.T):
            pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K); pre[:, 0] += drive; x = torch.tanh(pre + self.b)
        return torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo


def tgt(R): return HC + (HH - HC) * R


def errmap_of(hr, R):
    """hr (B,2) region entropies -> per-cell error of the cell's region (B,H,W)."""
    e = hr - torch.tensor([HC, HH]); return e[:, 0, None, None] * (1 - R) + e[:, 1, None, None] * R


def choose(player, b, k, hr, bank, R, rng, net=None):
    n, H, W = b.shape; m = np.zeros_like(b)
    if player == 'none': return m
    if player == 'vol':
        with torch.no_grad():
            Rt = torch.tensor(R, dtype=torch.float32)
            sc = net(torch.tensor(b, dtype=torch.float32), errmap_of(torch.tensor(hr), Rt), torch.tensor(bank, dtype=torch.float32), Rt).numpy().reshape(n, -1)
        for i in range(n):
            if k[i] > 0: m[i].flat[np.argpartition(-sc[i], k[i] - 1)[:k[i]]] = 1
        return m
    for i in range(n):
        low = hr[i] < np.array([HC, HH]); high = ~low
        defi = np.abs(hr[i] - np.array([HC, HH]))
        cand_sets = []
        for r in (0, 1):
            reg = (R[i] == r)
            if low[r]: cand_sets.append((defi[r], np.flatnonzero(reg & (b[i] == 0))))  # births where too calm
            elif player == 'thermo2' and high[r]: cand_sets.append((defi[r], np.flatnonzero(reg & (b[i] == 1))))  # deaths where too busy
        if not cand_sets or k[i] == 0: continue
        tot = sum(d for d, _ in cand_sets) + 1e-9; left = k[i]
        for j, (d, cells) in enumerate(cand_sets):
            kk = left if j == len(cand_sets) - 1 else int(round(k[i] * d / tot)); kk = min(kk, len(cells)); left -= kk
            if kk > 0: m[i].flat[rng.choice(cells, kk, replace=False)] = 1
    return m


def rh_np(b, R): return region_h(torch.tensor(b, dtype=torch.float32), torch.tensor(R, dtype=torch.float32)).numpy()
def S_np(b): return total_S(torch.tensor(b, dtype=torch.float32)).numpy()


def episode(player, n, rounds, seed, mapkind, net=None, size=32, keep=False):
    rng = np.random.default_rng(seed); b = (rng.random((n, size, size)) < 0.35).astype(np.uint8)
    R = np.stack([make_map(mapkind, size, rng) for _ in range(n)]).astype(np.uint8)
    bank = np.zeros(n); H, births = [], {0: [], 1: []}; frames = []
    for t in range(rounds):
        S0 = S_np(b); b = ca_step(b, 'life'); S1 = S_np(b)
        bank += ETA * (S0 - S1); k = np.floor(np.clip(bank, 0, size * size)).astype(int); bank -= k
        hr = rh_np(b, R); m = choose(player, b, k, hr, bank, R, rng, net)
        for r in (0, 1):
            f = (m == 1) & (R == r)
            if f.sum(): births[r].append(float(((b == 0) & f).sum() / f.sum()))
        if keep and t % 3 == 0: frames.append((b[0].copy(), m[0].copy()))
        b = b ^ m; H.append(rh_np(b, R))
    H = np.array(H)  # (rounds, n, 2)
    e = np.abs(H[50:] - np.array([HC, HH]))
    res = dict(map=mapkind, size=size, err=float(e.mean()), err_calm=float(e[..., 0].mean()), err_churn=float(e[..., 1].mean()),
               h_calm=float(H[50:, :, 0].mean()), h_churn=float(H[50:, :, 1].mean()),
               births_share_calm=float(np.mean(births[0])) if births[0] else None, births_share_churn=float(np.mean(births[1])) if births[1] else None)
    return (res, frames, R[0]) if keep else res


def train_grad(seed, iters=600, B=16, Rn=24, lr=3e-3, tau=4.0, size=32):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Player2(); opt = torch.optim.Adam(net.parameters(), lr)
    sim = Vol('tied', size); sim.load_state_dict(torch.load(SIM))
    for p in sim.parameters(): p.requires_grad_(False)
    log = []
    for it in range(iters):
        b = (rng.random((B, size, size)) < 0.35).astype(np.uint8)
        for _ in range(rng.integers(0, 150)): b = ca_step(b, 'life')
        R = torch.tensor(np.stack([make_map('random', size, rng) for _ in range(B)]), dtype=torch.float32)
        s = torch.tensor(b, dtype=torch.float32); bank = torch.zeros(B); L = 0
        for t in range(Rn):
            S0 = total_S(s).detach(); lg = sim(s); soft = torch.sigmoid(lg / tau); s = (lg > 0).float() + soft - soft.detach()
            S1 = total_S(s).detach(); bank = bank + ETA * (S0 - S1); k = torch.floor(bank.clamp(0, size * size)); bank = bank - k
            hr = region_h(s, R).detach(); sc = net(s, errmap_of(hr, R), bank, R).view(B, -1)
            srt = sc.sort(1, descending=True).values; kk = k.long().clamp_min(1) - 1
            thr = srt.gather(1, kk[:, None]).detach(); hard = ((sc >= thr) & (k[:, None] > 0)).float()
            sm = torch.sigmoid((sc - thr) / 0.5) * (k[:, None] > 0).float(); m = (hard + sm - sm.detach()).view(B, size, size)
            s = s + (1 - 2 * s) * m
            L = L + ((region_h(s, R) - torch.tensor([HC, HH])) ** 2).sum(1).mean()
        opt.zero_grad(); (L / Rn).backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if (it + 1) % 50 == 0:
            r = episode('vol', 8, 150, 5000 + it, 'stripes8', net); log.append((it + 1, round(r['err'], 4)))
            print('grad', it + 1, round(r['err'], 4), round(r['h_calm'], 3), round(r['h_churn'], 3), flush=True)
    return net, log


MAPS = ['stripes8', 'checker', 'disk']
if __name__ == '__main__':
    os.makedirs('results/demon2', exist_ok=True); NT = int(os.environ.get('NTEST', 32))
    tag = f'hc{HC}_hh{HH}_eta{ETA}'
    if sys.argv[1] == 'train':
        seed = int(sys.argv[2]); t0 = time.time(); net, log = train_grad(seed)
        torch.save(net.state_dict(), f'runs/demon2_{seed}_{tag}.pt'); res = dict(seed=seed, train_log=log, secs=round(time.time() - t0))
        res['tests'] = [episode('vol', NT, 300, 777, mk, net, size) for mk in MAPS for size in (32, 64)]
        json.dump(res, open(f'results/demon2/train_{seed}_{tag}.json', 'w'), indent=1)
    else:
        player = sys.argv[2]; res = dict(player=player)
        res['tests'] = [episode(player, NT, 300, 777, mk, None, size) for mk in MAPS for size in (32, 64)]
        json.dump(res, open(f'results/demon2/eval_{player}_{tag}.json', 'w'), indent=1)
    for t in res['tests']: print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()}), flush=True)
