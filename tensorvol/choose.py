"""Choosing one of several near-equal options: local inhibition, ring-wide mean, and a tensor (log 2026-12-13 12:20).

Hand-set dynamics, no school (L15: do not re-run a choosing school without a new ingredient; this asks which ingredient). A ring of
n = 64 m points (even angles, random phase, jitter 0.02 rad). K options are input bumps (width 0.15 rad) spaced evenly round the ring
with a random turn; heights 1, one of them 1 + eps; small noise each step. Field:
    u <- u + dt (-u + I + we * E[f(u)] - wi * Inh[f(u)] + noise),   f(u) = tanh(relu(u))
E = mean of f over points within 0.15 rad (density-averaged). Inh:
  L  mean of f over points within R rad (local; R = 0.3, 1.0, 2.0; options sit pi, 2.09 or 1.57 rad apart)
  G  mean of f over the whole ring (one number; still a mean, so it does not change with density)
  T  tensor: K units, one per option, all-to-all inhibition by the sum of the K units (u_k for option k; the same equations)
After 400 steps (dt 0.1) a trial scores 'right' when exactly one option is active (peak f > half the largest) and it is the taller.
  python tensorvol/choose.py   -> tensorvol/results/choose.json   (200 trials per cell)
  JIT=0 ARMS=G TAG=_even python tensorvol/choose.py   -> the ring-wide arm on exactly even rings (is the miss the sample or the noise?)"""
import os, json, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH, EXC, DT, STEPS, NOISE, WE = 0.15, 0.15, 0.1, 400, 0.02, 2.0
JIT = float(os.environ.get('JIT', '0.02'))   # jitter of point angles (rad); JIT=0 is an exactly even ring
WI_FIELD = WI_TENSOR = 2.5     # one fully active option inhibits by WI (G: everywhere; L: within R; T: every unit)


def f(u): return np.tanh(np.maximum(u, 0))


def angdist(a, b): return np.abs(np.angle(np.exp(1j * (a[:, None] - b[None]))))


def trial_field(arm, K, eps, m, R, rng, wi=WI_FIELD, steps=STEPS):
    n = int(round(64 * m)); th = rng.uniform(0, 2 * np.pi) + 2 * np.pi * np.arange(n) / n + JIT * rng.standard_normal(n)
    opt = rng.uniform(0, 2 * np.pi) + 2 * np.pi * np.arange(K) / K; hi = rng.integers(K); amp = np.ones(K); amp[hi] += eps
    I = (amp[None] * np.exp(-0.5 * (angdist(th, opt) / WIDTH) ** 2)).sum(1)
    D = angdist(th, th); Me = (D <= EXC).astype(float); Me /= Me.sum(1, keepdims=True)
    if arm == 'G': Mi = np.full((n, n), 1.0 / n)
    else: Mi = (D <= R).astype(float); Mi /= Mi.sum(1, keepdims=True)
    # scale so one fully active bump (about 2 WIDTH wide) inhibits by wi: the ring-wide mean is that bump's share of the ring, a local
    # mean over R is its share of the window. A density-free constant (2 WIDTH / 2 pi or 2 WIDTH / 2 R) in both arms.
    share = (2 * WIDTH) / (2 * np.pi) if arm == 'G' else min(1.0, (2 * WIDTH) / (2 * R))
    u = np.zeros(n)
    for t in range(steps):
        fu = f(u); u = u + DT * (-u + I + WE * Me @ fu - wi / share * (Mi @ fu) + NOISE * rng.standard_normal(n) / np.sqrt(DT))
    fu = f(u); near = angdist(opt, th) <= 2 * WIDTH
    peak = np.array([fu[near[k]].max() if near[k].any() else 0 for k in range(K)])
    return score(peak, hi)


def trial_tensor(K, eps, rng, wi=WI_TENSOR, steps=STEPS):
    hi = rng.integers(K); amp = np.ones(K); amp[hi] += eps; u = np.zeros(K)
    for t in range(steps):
        fu = f(u); u = u + DT * (-u + amp + WE * fu - wi * fu.sum() + NOISE * rng.standard_normal(K) / np.sqrt(DT))
    return score(f(u), hi)


def score(peak, hi):
    if peak.max() < 0.2: return 'none'
    on = peak > 0.5 * peak.max()
    if on.sum() > 1: return 'several'
    return 'right' if on[hi] else 'wrong'


def main():
    trials = int(os.environ.get('TRIALS', '200')); rows = []; t0 = time.time()
    arms = [('T', None)] + [('G', None)] + [('L', R) for R in (0.3, 1.0, 2.0)]
    arms = [a for a in arms if (a[0] if a[1] is None else f'L{a[1]:g}') in os.environ.get('ARMS', 'T,G,L0.3,L1,L2').split(',')]
    for K in (2, 3, 4):
        for eps in (0.0, 0.02, 0.05, 0.2):
            for arm, R in arms:
                for m in ((1,) if arm == 'T' else (0.5, 1, 2, 3)):
                    rng = np.random.default_rng(int(1000 * K + 100 * eps * 100 + 10 * m) + (0 if R is None else int(100 * R)))
                    out = [trial_tensor(K, eps, rng) if arm == 'T' else trial_field(arm, K, eps, m, R, rng) for _ in range(trials)]
                    row = dict(arm=arm if R is None else f'L{R:g}', K=K, eps=eps, m=m, **{k: out.count(k) / trials for k in ('right', 'wrong', 'several', 'none')})
                    rows.append(row); print(json.dumps(row), f'{time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); out = f'{HERE}/results/choose{os.environ.get("TAG", "")}.json'
    json.dump(dict(jit=JIT, steps=STEPS, dt=DT, width=WIDTH, exc=EXC, wi_field=WI_FIELD, wi_tensor=WI_TENSOR, noise=NOISE, trials=trials, rows=rows), open(out, 'w'), indent=1)
    print('wrote', out)


if __name__ == '__main__':
    main()
