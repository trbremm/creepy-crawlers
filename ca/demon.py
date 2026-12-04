"""Entropy-goal player for Game of Life (a small Maxwell's demon).
Each round: one Life step; the coarse entropy it removed (S = h(2x2 patches) x cells, bits) is added to a bank (negative when
Life raises S); the player flips floor(bank) cells (1 bit each). Goal: hold h(2x2) at a target HSTAR (bits per cell).
Players: none | random | near (random dead cells with 1-3 live neighbours) | thermo (random, only while h < HSTAR) | vol (trained tied volume, top-k cells).
Usage:
  python demon.py eval PLAYER [SEED]            baselines (and vol from runs/demon_vol_<SEED>.pt)
  python demon.py train SEED                    MODE=grad (exact Life volume as differentiable simulator, straight-through)
                                                MODE=es   (evolution strategies with real Life)
Env: HSTAR (0.6), ETA (1.0: share of the erased bits paid into the bank), SIZE (32), ROUNDS (300), NTEST (32)."""
import sys, os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from ca import Vol, ca_step
torch.set_num_threads(1)
HSTAR = float(os.environ.get('HSTAR', 0.6)); ETA = float(os.environ.get('ETA', 1.0)); SIZE = int(os.environ.get('SIZE', 32))
SIM = 'runs/hlschool_scratch_1.pt'  # the exact Life volume (64/64 exact 200-step rollouts)


# ---------- entropy (torch, differentiable on 0/1 or soft boards) ----------
def patch_probs(b):
    """b (B,H,W) in [0,1]. Distribution of the 16 overlapping 2x2 patch configurations, (B,16)."""
    c = [b, torch.roll(b, -1, 2), torch.roll(b, -1, 1), torch.roll(b, (-1, -1), (1, 2))]
    out = []
    for k in range(16):
        p = torch.ones_like(b)
        for i in range(4): p = p * (c[i] if (k >> i) & 1 else 1 - c[i])
        out.append(p.mean((1, 2)))
    return torch.stack(out, 1)


def h2(b):
    p = patch_probs(b); return -(p * torch.log2(p.clamp_min(1e-12))).sum(1) / 4  # bits per cell


# ---------- players ----------
class Player(nn.Module):
    """Tied volume (8 layers, 3x3 links to own and adjacent layers, 5 settles) that sees the board, the global entropy error
    and the bank, and scores every cell."""
    def __init__(self, D=8, T=5):
        super().__init__(); self.D, self.T = D, T
        band = (torch.arange(D)[:, None] - torch.arange(D)[None]).abs() <= 1
        self.register_buffer('band', band[:, :, None, None].float())
        self.K = nn.Parameter(torch.randn(D, D, 3, 3) * 0.3); self.b = nn.Parameter(torch.zeros(D, 1, 1))
        self.win = nn.Parameter(torch.randn(3) * 0.5)  # board, entropy error, bank
        self.wo = nn.Parameter(torch.randn(D) * 0.3); self.bo = nn.Parameter(torch.zeros(1))

    def forward(self, s, err, bank):
        B, H, W = s.shape; x = s.new_zeros(B, self.D, H, W); K = self.K * self.band
        drive = self.win[0] * (2 * s - 1) + (self.win[1] * err * 5 + self.win[2] * torch.log1p(bank.clamp_min(0)) / 3)[:, None, None]
        for _ in range(self.T):
            pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K); pre[:, 0] += drive; x = torch.tanh(pre + self.b)
        return torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo


def nbrs(b): return sum(np.roll(np.roll(b, i, 1), j, 2) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))


def choose(player, b, k, err, bank, rng, net=None):
    """b (n,H,W) uint8; k (n,) flips. Returns a 0/1 flip mask."""
    n, H, W = b.shape; m = np.zeros_like(b)
    if player == 'none': return m
    if player == 'thermo': k = np.where(err < 0, k, 0); player = 'random'  # random flips, only while below the target
    if player == 'vol':
        with torch.no_grad(): sc = net(torch.tensor(b, dtype=torch.float32), torch.tensor(err, dtype=torch.float32),
                                       torch.tensor(bank, dtype=torch.float32)).numpy().reshape(n, -1)
    else:
        sc = rng.random((n, H * W))
        if player == 'near':
            nb = nbrs(b); ok = ((b == 0) & (nb >= 1) & (nb <= 3)).reshape(n, -1); sc = sc + ok  # eligible cells first
    for i in range(n):
        if k[i] > 0: m[i].flat[np.argpartition(-sc[i], k[i] - 1)[:k[i]]] = 1
    return m


def h2np(b): return h2(torch.tensor(b, dtype=torch.float32)).numpy()


def episode(player, n, rounds, seed, net=None, size=SIZE, start_age=0):
    rng = np.random.default_rng(seed); b = (rng.random((n, size, size)) < 0.35).astype(np.uint8)
    for _ in range(start_age): b = ca_step(b, 'life')
    bank = np.zeros(n); hs, flips, near_share, births = [], [], [], []
    for t in range(rounds):
        S0 = h2np(b) * size * size; b = ca_step(b, 'life'); S1 = h2np(b) * size * size
        bank += ETA * (S0 - S1); k = np.floor(np.clip(bank, 0, size * size)).astype(int); bank -= k
        err = h2np(b) - HSTAR; m = choose(player, b, k, err, bank, rng, net)
        if m.sum():
            nb = nbrs(b); near_share.append(float(((nb > 0) & (m == 1)).sum() / m.sum())); births.append(float(((b == 0) & (m == 1)).sum() / m.sum()))
        b = b ^ m; hs.append(h2np(b)); flips.append(k.mean())
    hs = np.array(hs)  # (rounds, n)
    return dict(err_50_300=float(np.abs(hs[50:] - HSTAR).mean()), h_mean_50_300=float(hs[50:].mean()),
                h_curve=[round(float(x), 3) for x in hs.mean(1)[::10]], dead_share_end=float((b.sum((1, 2)) == 0).mean()),
                density_end=float(b.mean()), flips_per_round=float(np.mean(flips)),
                flips_next_to_life=float(np.mean(near_share)) if near_share else None, flips_births=float(np.mean(births)) if births else None)


# ---------- training ----------
def train_grad(seed, iters=600, B=16, R=24, lr=3e-3, tau=4.0):
    """Exact Life volume as a differentiable simulator. Forward is exact (0/1 boards, hard top-k flips); backward uses
    sigmoid(logits/tau) for the Life step and sigmoid((score - kth score)/tau_f) for the flip mask (straight-through)."""
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Player(); opt = torch.optim.Adam(net.parameters(), lr)
    sim = Vol('tied', SIZE); sim.load_state_dict(torch.load(SIM))
    for p in sim.parameters(): p.requires_grad_(False)
    log = []
    for it in range(iters):
        b = (rng.random((B, SIZE, SIZE)) < 0.35).astype(np.uint8); age = rng.integers(0, 150)
        for _ in range(age): b = ca_step(b, 'life')
        s = torch.tensor(b, dtype=torch.float32); bank = torch.zeros(B); L = 0
        for t in range(R):
            S0 = h2(s).detach() * SIZE * SIZE
            lg = sim(s); soft = torch.sigmoid(lg / tau); s = (lg > 0).float() + soft - soft.detach()
            S1 = h2(s).detach() * SIZE * SIZE; bank = bank + ETA * (S0 - S1); k = torch.floor(bank.clamp(0, SIZE * SIZE)); bank = bank - k
            err = (h2(s) - HSTAR).detach(); sc = net(s, err, bank).view(B, -1)
            srt = sc.sort(1, descending=True).values; kk = k.long().clamp_min(1) - 1
            thr = srt.gather(1, kk[:, None]).detach(); hard = ((sc >= thr) & (k[:, None] > 0)).float()
            sm = torch.sigmoid((sc - thr) / 0.5) * (k[:, None] > 0).float(); m = (hard + sm - sm.detach()).view(B, SIZE, SIZE)
            s = s + (1 - 2 * s) * m
            L = L + ((h2(s) - HSTAR) ** 2).mean()
        opt.zero_grad(); (L / R).backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if (it + 1) % 50 == 0:
            r = episode('vol', 8, 150, 5000 + it, net); log.append((it + 1, round(r['err_50_300'], 4))); print('grad', it + 1, r['err_50_300'], r['h_mean_50_300'], flush=True)
    return net, log


def train_es(seed, gens=300, pop=24, sigma=0.05, lr=0.03, n=8, rounds=150):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Player()
    theta = torch.nn.utils.parameters_to_vector(net.parameters()).detach().clone(); log = []
    adam_m = torch.zeros_like(theta); adam_v = torch.zeros_like(theta)
    for g in range(gens):
        eps = torch.randn(pop // 2, theta.numel()); eps = torch.cat([eps, -eps]); fit = np.zeros(pop); es = int(rng.integers(1e9))
        for i in range(pop):
            torch.nn.utils.vector_to_parameters(theta + sigma * eps[i], net.parameters())
            fit[i] = -episode('vol', n, rounds, es, net)['err_50_300']  # same soups for the whole population
        rank = torch.tensor((np.argsort(np.argsort(fit)) / (pop - 1) - 0.5), dtype=torch.float32)
        grad = (rank[:, None] * eps).sum(0) / (pop * sigma)
        adam_m = 0.9 * adam_m + 0.1 * grad; adam_v = 0.999 * adam_v + 0.001 * grad ** 2
        theta = theta + lr * (adam_m / (1 - 0.9 ** (g + 1))) / ((adam_v / (1 - 0.999 ** (g + 1))).sqrt() + 1e-8)
        if (g + 1) % 10 == 0: log.append((g + 1, round(float(-fit.mean()), 4))); print('es', g + 1, -fit.mean(), -fit.max(), flush=True)
    torch.nn.utils.vector_to_parameters(theta, net.parameters()); return net, log


if __name__ == '__main__':
    os.makedirs('results/demon', exist_ok=True)
    ROUNDS, NTEST = int(os.environ.get('ROUNDS', 300)), int(os.environ.get('NTEST', 32))
    if sys.argv[1] == 'train':
        seed = int(sys.argv[2]); mode = os.environ.get('MODE', 'grad'); t0 = time.time()
        net, log = train_grad(seed) if mode == 'grad' else train_es(seed)
        torch.save(net.state_dict(), f'runs/demon_{mode}_{seed}_h{HSTAR}_eta{ETA}.pt')
        res = dict(mode=mode, seed=seed, hstar=HSTAR, eta=ETA, train_log=log, secs=round(time.time() - t0))
        for size in (32, 64): res[f'test_{size}'] = episode('vol', NTEST, ROUNDS, 777, net, size)
        json.dump(res, open(f'results/demon/train_{mode}_{seed}_h{HSTAR}_eta{ETA}.json', 'w'), indent=1)
        print(json.dumps({k: v for k, v in res.items() if k != 'train_log'})[:1500], flush=True)
    else:
        player = sys.argv[2]; res = dict(player=player, hstar=HSTAR, eta=ETA); net = None
        if player == 'vol':  # env CKPT = a trained player's .pt
            net = Player(); net.load_state_dict(torch.load(os.environ['CKPT'])); res['ckpt'] = os.environ['CKPT']
            player_name = 'vol_' + os.path.basename(os.environ['CKPT'])[:-3]
        else: player_name = player
        for size in (32, 64): res[f'test_{size}'] = episode(player, NTEST, ROUNDS, 777, net, size)
        json.dump(res, open(f'results/demon/eval_{player_name}_h{HSTAR}_eta{ETA}.json', 'w'), indent=1); print(json.dumps(res)[:1500], flush=True)
