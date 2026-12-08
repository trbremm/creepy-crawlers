"""Motion school: "which way does the world slide?" (vision/PLAN.md section 2).
Scenes: a textured surround (5-10 blobs of width 0.8-2.5 ommatidia, or a sum of 1-3 gratings of wavelength >= 3 ommatidia, on a floor,
with noise) turning round the eye at v(t) ommatidia per tick, v = 0.5 * cord.line (steps and ramps held 8-60 ticks), so |v| <= 0.5.
Teacher: every slice outputs v / 0.5 (dip code: the eye's number is the mean read-out). Positive = the world slides toward + phi (left).
Speeds are in ommatidia per tick, so the same local rule should hold at any N. New texture every 40-80 ticks.
  SEED=1 python motion.py             -> runs/motion_s<seed>.pt, results/motion_s<seed>.json (train at N=12, tests at N=6..32)
  python motion.py test               -> results/motion_test.json (all seeds; texture kinds: mixed, blobs, gratings, single bar)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'bug'))
import eye as E, cord
SEED, STEPS, NTRAIN = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('N', '12'))
BATCH, T, SETTLE, VMAX = 32, 100, 5, 0.5
SUF = os.environ.get('SUF', '')


def texture(N, rng, kind):
    x = np.arange(N)
    if kind == 'mixed': kind = rng.choice(['blobs', 'gratings'])
    if kind == 'blobs':
        n = int(rng.integers(5, 11)); c = rng.uniform(0, N, n); w = rng.uniform(0.8, 2.5, n); a = rng.uniform(-1, 1, n)
        return lambda sh: (a[:, None] * np.exp(-((np.remainder(x[None] - c[:, None] - sh + N / 2, N) - N / 2) ** 2) / (2 * w[:, None] ** 2))).sum(0)
    if kind == 'gratings':
        n = int(rng.integers(1, 4)); kmax = max(1, N // 3); k = rng.integers(1, kmax + 1, n); a = rng.uniform(0.3, 1, n); p = rng.uniform(0, 2 * math.pi, n)
        return lambda sh: (a[:, None] * np.cos(2 * math.pi * k[:, None] * (x[None] - sh) / N + p[:, None])).sum(0)
    if kind == 'bar':
        c = rng.uniform(0, N); w = rng.uniform(1.0, 2.0)
        return lambda sh: np.exp(-((np.remainder(x - c - sh + N / 2, N) - N / 2) ** 2) / (2 * w ** 2)) * 2 - 0.5
    raise ValueError(kind)


def scenes(B, T, N, rng, kind='mixed', hold=(40, 81)):
    v = (VMAX * cord.line(B, T, rng)).numpy(); x = np.zeros((B, T, N), np.float32); fresh = np.zeros((B, T), np.float32)
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(*hold)); f = texture(N, rng, kind); g = rng.uniform(0.15, 0.4); fl = rng.uniform(0.3, 0.6); sh = 0.0; fresh[b, t:t + SETTLE] = 1
            for k in range(min(h, T - t)):
                sh += v[b, t + k]; x[b, t + k] = np.clip(fl + g * f(sh) + 0.03 * rng.standard_normal(N), 0, 1)
            t += h
    fresh[:, :SETTLE] = 1
    return torch.tensor(x), torch.tensor(v / VMAX), torch.tensor(fresh)


def train():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 47); net = E.Part(SEED, 1 + E.DERIV); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        x, y, fresh = scenes(BATCH, T, NTRAIN, rng); out = E.run(net.params(), x, E.W2.NOISE); m = (1 - fresh)[..., None]
        loss = (((out - y[..., None]) ** 2) * m).sum() / (m.sum() * NTRAIN); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'motion s{SEED}{SUF} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'motion_s{SEED}{SUF}'); return net.params(True), hist, time.time() - t0


@torch.no_grad()
def score(p, N, rng, kind, B=64, T=160):
    x, y, fresh = scenes(B, T, N, rng, kind, hold=(T, T + 1)); o = E.run(p, x).mean(-1); m = fresh == 0; o, y = o[m], y[m]
    big = y.abs() > 0.2; sl = (y.abs() > 0.02) & (y.abs() < 0.2)
    return dict(rmse=float(torch.sqrt(((o - y) ** 2).mean())), sign=float(((o > 0) == (y > 0))[big].float().mean()), sign_slow=float(((o > 0) == (y > 0))[sl].float().mean()), corr=float(np.corrcoef(o.numpy(), y.numpy())[0, 1]),
                still=float(o[y.abs() < 0.02].abs().mean()) if (y.abs() < 0.02).any() else None)


def tests(p):
    ev = {}
    for N in (6, 8, 12, 16, 24, 32):
        for kind in ('mixed', 'blobs', 'gratings', 'bar'): ev[f'N{N}_{kind}'] = score(p, N, np.random.default_rng(100 * N + len(kind)), kind)
    return ev


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        res = {}
        for sd in (1, 2, 3):
            fn = f'motion_s{sd}{SUF}'
            if os.path.exists(f'{HERE}/runs/{fn}.pt'): res[f's{sd}'] = tests(E.load(fn, sd, 1 + E.DERIV))
        for k, ev in res.items():
            for kind in ('mixed', 'blobs', 'gratings', 'bar'):
                print(k, kind, ' | '.join(f"N{N}: sign {ev[f'N{N}_{kind}']['sign']:.2f} rmse {ev[f'N{N}_{kind}']['rmse']:.2f} r {ev[f'N{N}_{kind}']['corr']:.2f}" for N in (6, 8, 12, 16, 24, 32)), flush=True)
        fn = f'{HERE}/results/motion_test{SUF}.json'
        while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
        json.dump(res, open(fn, 'w'), indent=1); return
    p, hist, sec = train(); ev = tests(p)
    for k, v in ev.items(): print(f'motion s{SEED}{SUF}', k, {a: (round(b, 3) if b is not None else None) for a, b in v.items()}, flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, n_train=NTRAIN, deriv=E.DERIV, mirror=E.MIRROR, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/motion_s{SEED}{SUF}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
