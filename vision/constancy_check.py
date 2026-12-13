"""Does the probe-and-template fit (vision/constancy.py) measure the texture's real gain? Same 64 drums (same first textures, ticks < 55):
run 1, still drum, the probe alone, no reflex: least-squares gain of the eye on the frozen F's prediction of the probe's flow.
run 2, the drum held at +-0.2, no movement: the eye's mean report / its mean over drums (the true relative gain at the drum's timescale).
Also run 3: a SLOW probe (holds 15-30 ticks). Prints corr(fit gain, true gain) for each.  FSEED=1 python -B vision/constancy_check.py"""
import os, sys, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drum as DR, steady as ST
FSEED = int(os.environ.get('FSEED', '1')); B, TT = 64, 55
pf = torch.load(f'{HERE}/runs/eff_fwd_s{FSEED}.pt')


def run(q, d):
    rng = np.random.default_rng(3); D = DR.Drum(B, 12, 2.0, 's1', rng); Fq = ST.Strip(pf, 2.0, np.random.default_rng(4), B); F, P = [], []
    u = np.zeros(B, np.float32)
    for t in range(TT): f, v, w = D.step(q[:, t], d[:, t]); F.append(f); P.append(Fq(torch.tensor(q[:, t])).numpy())
    return np.stack(F, 1), np.stack(P, 1)


def tele(hold, A=0.15, seed=7):
    r = np.random.default_rng(seed); q = np.zeros((B, TT), np.float32)
    for b in range(B):
        t, s = 0, r.choice([-1.0, 1.0])
        while t < TT: h = int(r.integers(*hold)); q[b, t:t + h] = s * A; s = -s; t += h
    return q


d = np.full((B, TT), 0.2, np.float32); d[B // 2:] = -0.2
Fd, _ = run(np.zeros((B, TT), np.float32), d); true = (Fd[:, 15:] * np.sign(d[:, :1])).mean(1); true = true / true.mean()
for name, hold in (('fast probe 3-6', (3, 7)), ('slow probe 15-30', (15, 31))):
    q = tele(hold); F, P = run(q, np.zeros((B, TT), np.float32))
    F, P = F[:, 10:] - F[:, 10:].mean(1, keepdims=True), P[:, 10:]
    g = (F * P).sum(1) / (P * P).sum(1); print(f'{name}: fit gain mean {g.mean():.2f} sd {g.std():.2f}; corr with true gain {np.corrcoef(g, true)[0, 1]:.2f}')
print(f'true gain sd {true.std():.2f}')
