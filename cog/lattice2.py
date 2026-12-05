"""Lattice v2 for the correlation school: read the clock across hands instead of per hand.
Each hand (period P_s) turns every step and keeps a weakly leaking sum of the pokes' phasors (memory ~80 steps). Each flash adds the hands'
current values to that channel's accumulator acc_s. Reading the clock: for every candidate delay L, turn each hand back by L and add the
hands up: S(L) = Re sum_s acc_s exp(-i 2 pi L / P_s). At the true delay all hands agree and add up; elsewhere they disagree (the
odometer / vernier readout). Channel score = peak of S over L, divided by its noise level. Learned: 2 numbers (scale, bias) on the score
difference, trained on delays 2-8 only.
Usage: python lattice2.py SEED"""
import sys, json, math, numpy as np, torch, corr
torch.set_num_threads(1)
LMAX = 80


def hands(kind):
    if kind == 'odo5': return [2, 4, 8, 16, 32]
    if kind == 'odo6': return [2, 4, 8, 16, 32, 64]
    if kind == 'vern16': return [2 * 1.2 ** k for k in range(16)]         # 2 .. 30.8, ratio 1.2
    if kind == 'vern5': return [16 * 1.2 ** k for k in range(5)]          # 16 .. 33: close periods, their beats give long range
    if kind == 'vern5w': return [2 * 2 ** (k * 0.0) * 1.2 ** k for k in range(5)]   # 2 .. 4.1: close, short
    raise ValueError(kind)


def score(x, H, tau=80.0, shuffle=False):
    x = torch.tensor(x); poke = x[:, :, 0]
    if shuffle: poke = torch.stack([p[torch.randperm(len(p))] for p in poke])
    Bn, T = poke.shape; P = torch.tensor(H, dtype=torch.float64)
    rot = torch.exp(1j * 2 * math.pi / P) * math.exp(-1 / tau)
    z = torch.zeros(Bn, len(H), dtype=torch.complex128); acc = torch.zeros(Bn, 2, len(H), dtype=torch.complex128)
    for t in range(T):
        z = z * rot + poke[:, t:t + 1].double(); acc = acc + x[:, t, 1:3, None].double() * z[:, None]
    L = torch.arange(1, LMAX + 1, dtype=torch.float64)
    back = torch.exp(-1j * 2 * math.pi * L[:, None] / P[None, :]) * torch.exp(L[:, None] / tau)   # turn back by L (and undo the leak)
    S = torch.einsum('bch,lh->bcl', acc, back).real                                              # B, 2, L
    pk = S.max(-1).values; noise = S.std(-1) + 1e-6
    sc = pk / noise
    return (sc[:, 0] - sc[:, 1]).float()


if __name__ == '__main__':
    seed = int(sys.argv[1]); rng = np.random.default_rng(seed); out = {'seed': seed}
    tests = {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160), 'weak link 60%': dict(link=0.6)}
    trng = np.random.default_rng(4242); TX = {k: corr.batch(trng, 2000, **kw) for k, kw in tests.items()}
    for kind in ('odo5', 'odo6', 'vern16', 'vern5', 'vern5w', 'odo5_shuffled'):
        H = hands(kind.split('_')[0]); sh = kind.endswith('shuffled')
        x, y = corr.batch(rng, 2000); d = score(x, H, shuffle=sh); w = torch.zeros(2, requires_grad=True); opt = torch.optim.Adam([w], 0.05)
        for it in range(300):
            loss = torch.nn.functional.binary_cross_entropy_with_logits(w[0] * d + w[1], torch.tensor(y)); opt.zero_grad(); loss.backward(); opt.step()
        r = {}
        with torch.no_grad():
            for k, (x, y) in TX.items(): r[k] = round(float((((w[0] * score(x, H, shuffle=sh) + w[1]) > 0).float() == torch.tensor(y)).float().mean()), 3)
        out[kind] = r; print(kind, len(H), 'hands', r, flush=True)
    json.dump(out, open(f'res_lattice2_{seed}.json', 'w'))
