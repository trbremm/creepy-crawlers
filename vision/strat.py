"""Stratified moire eye for motion (owner, 2026-12-08 11:46: "Stratified volume for movement? Using moire as a principle").
Two strata of slices round the same ring, linked only by distance:
  stratum 0: N slices at pitch 1 (the ommatidia), radius offset 0;
  stratum 1: N+1 slices at pitch N/(N+1) round the same circumference, radius offset RHO (within reach of stratum 0).
Because the pitches differ by one slice per turn, the distances between the two strata's points drift slowly round the ring: the links
themselves carry one moire beat per turn (a vernier). A small slide of the scene moves where the two strata agree by N times as much.
Each stratum has its own part (bug/leg.Part: 16 points, places and listener curves learned); stratum 1 hears the scene sampled at its own
bearings, optionally one tick late (DELAY=1: the classic delayed arm of a motion detector). DERIV=1 adds the high-pass channel to both.
Read-out: the mean of stratum 0's read-outs (dip code), as motion.py. Also recorded: the arrow of each stratum (where the fringe sits).
  ARM=<name> SEED=1 python strat.py     -> runs/strat_<arm>_s<seed>.pt, results/strat_<arm>_s<seed>.json   (env DELAY, DERIV)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eye as E, motion as MO
W2, K = E.W2, E.K
SEED, STEPS, NTRAIN = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('N', '12'))
DELAY, RHO, ARM = int(os.environ.get('DELAY', '1')), float(os.environ.get('RHO', '0.7')), os.environ.get('ARM', 'moire')
MOIRE = int(os.environ.get('MOIRE', '1'))
# moire in time (owner, 12-08 13:21): each stratum sees the scene through a sample-and-hold refreshed every HOLD<k> ticks, starting at
# tick OFF<k>. HOLD0=4 HOLD1=5: the two rhythms beat (their refreshes coincide every 20 ticks), so the lag between the strata's latest
# samples sweeps 0..4 ticks and back. Control: HOLD0=HOLD1=4 with OFF1=2 (a fixed lag). HOLD=1 = no hold (as before).
HOLD0, HOLD1 = int(os.environ.get('HOLD0', '1')), int(os.environ.get('HOLD1', '1'))
OFF0, OFF1 = int(os.environ.get('OFF0', '0')), int(os.environ.get('OFF1', '0'))


def hold(x, P, off):
    """sample-and-hold along time: x [B, T, n] -> value at the latest refresh tick t' <= t with (t' - off) % P == 0"""
    if P <= 1: return x
    T = x.shape[1]; t = torch.arange(T); src = torch.clamp(t - torch.remainder(t - off, P), min=0); return x[:, src]   # stratum 1 has N + MOIRE slices: 1 = moire, 0 = the control with equal pitch (no beat)
BATCH, T = 32, 100


def resample(x, M):
    """x [B, T, N] on N bearings -> [B, T, M] on M bearings (linear interpolation round the ring)"""
    N = x.shape[-1]; pos = torch.arange(M) * N / M; i0 = pos.floor().long() % N; f = pos - pos.floor()
    return x[..., i0] * (1 - f) + x[..., (i0 + 1) % N] * f


class Strat:
    def __init__(self, Ps, N):
        """Ps: [part of stratum 0, part of stratum 1]"""
        self.N, M = N, N + MOIRE; cnt = [N, M]; pitch = [1.0, N / M]; rho = [0.0, RHO]
        own = torch.cat([torch.zeros(N * K, dtype=torch.long), torch.ones(M * K, dtype=torch.long)]); pt = torch.arange((N + M) * K) % K
        sl = torch.cat([torch.arange(N * K) // K, torch.arange(M * K) // K]).float()
        st = lambda key: torch.stack([p[key] for p in Ps])
        r = st('r')[own, pt] + torch.tensor(rho)[own]; th = st('th')[own, pt]; z = st('z')[own, pt]
        s = torch.tensor(pitch)[own] * (sl + z)
        x, y = r * torch.cos(th), r * torch.sin(th); n = len(s)
        dz = s[None, :] - s[:, None]; dz = dz - N * torch.round(dz / N)
        d = torch.sqrt((x[None] - x[:, None]) ** 2 + (y[None] - y[:, None]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2 * (1 - torch.eye(n)); bd = win[..., None] * torch.exp(-((d[..., None] - W2.CENTRES) / W2.BW) ** 2)
        Bc, Gc = st('B')[own], st('G')[own]                                              # listener = row i
        self.W = (bd * Bc[:, None]).sum(-1) + (bd * Gc[:, None]).sum(-1) * dz / d
        gin = [p['gin'] for p in Ps]; self.gin = torch.stack(gin)[own, pt]               # [n, C]
        self.ro = torch.stack([p['ro'][:, 0] for p in Ps])[own, pt]; self.c = torch.stack([p['c'][0] for p in Ps])[own]
        self.bias = torch.stack([p['bias'] for p in Ps])[own, pt]; self.A = torch.stack([p['A'].reshape(()) for p in Ps])[own]
        self.own, self.M = own, M

    def run(self, x, noise=0.0):
        """x [B, T, N] -> stratum-0 read-outs [B, T, N], stratum-1 read-outs [B, T, M]"""
        B, T, N = x.shape; x1 = resample(x, self.M); x = hold(x, HOLD0, OFF0); x1 = hold(x1, HOLD1, OFF1)
        if DELAY: x1 = torch.cat([x1[:, :1], x1[:, :-1]], 1)
        i0, i1 = E.inputs(x), E.inputs(x1)
        if not getattr(self, 'in1', True): i1 = torch.zeros_like(i1)          # stratum 1 hears stratum 0 only (column stack: medulla over lamina)                                                   # [B, T, *, C]
        inp = torch.cat([i0.repeat_interleave(K, 2), i1.repeat_interleave(K, 2)], 2)         # [B, T, n, C]
        drive = (inp * self.gin).sum(-1) + self.bias; h = torch.zeros(B, len(self.own)); o = []
        for t in range(T):
            h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(self.A * h + h @ self.W.T + drive[:, t])
            if noise: h = h + noise * torch.randn_like(h)
            o.append(h * self.ro + self.c)
        o = torch.stack(o, 1); a = o[..., :N * K].reshape(B, T, N, K).sum(-1); b = o[..., N * K:].reshape(B, T, self.M, K).sum(-1)
        return a, b


def train():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 47)
    nets = torch.nn.ModuleList([E.Part(SEED, 1 + E.DERIV), E.Part(SEED + 100, 1 + E.DERIV)]); opt = torch.optim.Adam(nets.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x, y, fresh = MO.scenes(BATCH, T, NTRAIN, rng); a, _ = Strat([n.params() for n in nets], NTRAIN).run(x, W2.NOISE); m = (1 - fresh)[..., None]
        loss = (((a - y[..., None]) ** 2) * m).sum() / (m.sum() * NTRAIN); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(nets.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'strat {ARM} s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    torch.save(dict(state=nets.state_dict()), f'{HERE}/runs/strat_{ARM}_s{SEED}.pt'); return [n.params(True) for n in nets], hist, time.time() - t0


@torch.no_grad()
def score(Ps, N, rng, kind, B=64, T=160):
    x, y, fresh = MO.scenes(B, T, N, rng, kind, hold=(T, T + 1))
    a, _ = Strat(Ps, N).run(x); o = a.mean(-1); m = fresh == 0; o, y = o[m], y[m]; big = y.abs() > 0.2; sl = (y.abs() > 0.02) & (y.abs() < 0.2)
    return dict(rmse=float(torch.sqrt(((o - y) ** 2).mean())), sign=float(((o > 0) == (y > 0))[big].float().mean()),
                sign_slow=float(((o > 0) == (y > 0))[sl].float().mean()), corr=float(np.corrcoef(o.numpy(), y.numpy())[0, 1]))


def tests(Ps):
    ev = {}
    for N in (6, 8, 12, 16, 24, 32):
        for kind in ('mixed', 'blobs', 'gratings', 'bar'): ev[f'N{N}_{kind}'] = score(Ps, N, np.random.default_rng(100 * N + len(kind)), kind)
    return ev


def main():
    Ps, hist, sec = train(); ev = tests(Ps)
    for k, v in ev.items(): print(f'strat {ARM} s{SEED}', k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(arm=ARM, seed=SEED, steps=STEPS, n_train=NTRAIN, delay=DELAY, moire=MOIRE, hold=[HOLD0, HOLD1], off=[OFF0, OFF1], deriv=E.DERIV, rho=RHO, hist=hist, test=ev, minutes=sec / 60),
              open(f'{HERE}/results/strat_{ARM}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
