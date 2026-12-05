"""Lattice v3 for the correlation school: one self-correcting lattice TIMER per recent poke (the path-integration lattice, counting steps).
Each poke starts a timer in the next of K slots (round robin). A timer is a set of hands (periods 2, 4, 8, 16, 32 steps, x2); every step
each hand turns by 2 pi / P plus neuron noise; the elapsed time is read coarse to fine (each hand refines the one above), and the reading
is fed back to put all hands in step (self-correction; switchable). Each flash reads every running timer and adds one vote for that
elapsed time to its channel's tally. Channel score = the tallest bar above the average bar. Learned: 2 numbers on the score difference
(delays 2-8 only). Range: elapsed times wrap at the biggest hand, but a fixed delay wraps to the same bar, so votes still pile up.
Usage: python lattice3.py SEED"""
import sys, json, math, numpy as np, torch, corr


def run(x, H, K=8, noise=0.0, correct=True, rng=None, shuffle=False):
    Bn, T, _ = x.shape; P = np.array(H, float); top = int(P.max()); poke = x[:, :, 0].copy()
    if shuffle: poke = np.stack([rng.permutation(p) for p in poke])
    ph = np.zeros((Bn, K, len(H))); on = np.zeros((Bn, K), bool); slot = np.zeros(Bn, int); tally = np.zeros((Bn, 2, top))
    for t in range(T):
        ph = ph + 2 * np.pi / P + (rng.normal(0, noise, ph.shape) if noise else 0)
        # read coarse to fine
        frac = (ph / (2 * np.pi)) % 1.0; v = frac[..., -1] * P[-1]
        for j in range(len(H) - 2, -1, -1):
            k = np.round((v - frac[..., j] * P[j]) / P[j]); v = k * P[j] + frac[..., j] * P[j]
        v = np.mod(np.round(v), top)
        if correct: ph = 2 * np.pi * v[..., None] / P            # self-correction: all hands agree with the reading
        for c in (0, 1):
            fl = x[:, t, 1 + c] > 0
            for s in range(K):
                m = fl & on[:, s]; np.add.at(tally, (np.nonzero(m)[0], c, v[m, s].astype(int)), 1)
        b = np.nonzero(poke[:, t] > 0)[0]                         # a poke starts a timer in the next slot
        ph[b, slot[b]] = 0; on[b, slot[b]] = True; slot[b] = (slot[b] + 1) % K
    sc = tally.max(-1) - tally.mean(-1)
    return torch.tensor(sc[:, 0] - sc[:, 1], dtype=torch.float32)


if __name__ == '__main__':
    seed = int(sys.argv[1]); rng = np.random.default_rng(seed); out = {'seed': seed}
    tests = {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160), 'weak link 60%': dict(link=0.6)}
    trng = np.random.default_rng(4242); TX = {k: corr.batch(trng, 1000, **kw) for k, kw in tests.items()}
    variants = {'odo x2, 5 hands': dict(H=[2, 4, 8, 16, 32]), 'odo x2 + 64 hand': dict(H=[2, 4, 8, 16, 32, 64]),
                'noise 0.3 rad, self-correcting': dict(H=[2, 4, 8, 16, 32], noise=0.3), 'noise 0.3 rad, no correction': dict(H=[2, 4, 8, 16, 32], noise=0.3, correct=False),
                'shuffled pokes (leak check)': dict(H=[2, 4, 8, 16, 32], shuffle=True)}
    for name, kw in variants.items():
        x, y = corr.batch(rng, 1000); d = run(x, rng=rng, **kw); w = torch.zeros(2, requires_grad=True); opt = torch.optim.Adam([w], 0.05)
        for it in range(300):
            loss = torch.nn.functional.binary_cross_entropy_with_logits(w[0] * d + w[1], torch.tensor(y)); opt.zero_grad(); loss.backward(); opt.step()
        r = {}
        with torch.no_grad():
            for k, (x, y) in TX.items(): r[k] = round(float((((w[0] * run(x, rng=rng, **kw) + w[1]) > 0).float() == torch.tensor(y)).float().mean()), 3)
        out[name] = r; print(name, r, flush=True)
    json.dump(out, open(f'res_lattice3_{seed}.json', 'w'))
