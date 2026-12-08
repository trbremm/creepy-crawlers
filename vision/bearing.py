"""Bearing school: "where is the bright thing?" (vision/PLAN.md section 1).
Scenes: 0-3 blobs (angular radius 10-45 deg, brightness 0.15-1; the runner-up at most 0.7 of the brightest) on a dim floor with noise,
drifting together at up to 2 deg per tick; a new scene every 15-40 ticks (so the part must follow its current input).
Teacher per slice: o_i* = s cos(phi_i - theta*), theta* = bearing of the brightest blob, s = min(1, a_max / 0.3), 0 in the dark.
The eye's arrow is then (s cos theta*, s sin theta*) at any N. Loss on every tick except the first SETTLE ticks after a scene change.
  SEED=1 python bearing.py            -> runs/bearing_s<seed>.pt, results/bearing_s<seed>.json (train at N=12, tests at N=6..32)
  python bearing.py test              -> results/bearing_test.json (all seeds, plus the raw-brightness baseline)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eye as E
SEED, STEPS, NTRAIN = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('N', '12'))
BATCH, T, SETTLE = 32, 80, int(os.environ.get('SETTLE', '6'))
SUF = os.environ.get('SUF', '')
NMIX = [int(n) for n in os.environ.get('NMIX', '').split(',') if n]   # train on several eye sizes (one per batch)


def scenes(B, T, N, rng, hold=(15, 41), nprob=(0.12, 0.48, 0.28, 0.12), fixed_n=None):
    """-> brightness x [B, T, N], target per slice y [B, T, N], target bearing th [B, T], strength s [B, T], fresh [B, T] (1 in settle window),
    nblob [B, T]"""
    ph = E.phis(N).numpy(); acc = 0.5 * 2 * math.pi / N
    x = np.zeros((B, T, N), np.float32); y = np.zeros_like(x); th = np.zeros((B, T), np.float32); s = np.zeros((B, T), np.float32)
    fresh = np.zeros((B, T), np.float32); nb = np.zeros((B, T), np.int64)
    for b in range(B):
        t = 0
        while t < T:
            h = int(rng.integers(*hold)); n = fixed_n if fixed_n is not None else int(rng.choice(4, p=nprob))
            a1 = rng.uniform(0.15, 1.0); amp = np.array([a1] + [a1 * rng.uniform(0.1, 0.7) for _ in range(n - 1)])[:n]
            c = rng.uniform(-math.pi, math.pi, n); r = np.deg2rad(rng.uniform(10, 45, n)); w = np.deg2rad(rng.uniform(-2, 2))
            floor = rng.uniform(0, 0.1); fresh[b, t:t + SETTLE] = 1
            for k in range(min(h, T - t)):
                cc = c + w * k; d = np.remainder(ph[None] - cc[:, None] + math.pi, 2 * math.pi) - math.pi
                v = floor + (amp[:, None] * np.exp(-d ** 2 / (2 * (r[:, None] ** 2 + acc ** 2)))).sum(0) + 0.04 * rng.standard_normal(N)
                x[b, t + k] = np.clip(v, 0, 1); nb[b, t + k] = n
                if n: si = min(1.0, a1 / 0.3); th[b, t + k] = cc[0]; s[b, t + k] = si; y[b, t + k] = si * np.cos(ph - cc[0])
            t += h
    f = lambda a: torch.tensor(a)
    return f(x), f(y), f(th), f(s), f(fresh), f(nb)


def train():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 31); net = E.Part(SEED); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        Nt = int(rng.choice(NMIX)) if NMIX else NTRAIN
        x, y, _, _, fresh, _ = scenes(BATCH, T, Nt, rng); out = E.run(net.params(), x, E.W2.NOISE); m = (1 - fresh)[..., None]
        loss = (((out - y) ** 2) * m).sum() / (m.sum() * Nt); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'bearing s{SEED}{SUF} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    E.save(net, f'bearing_s{SEED}{SUF}'); return net.params(True), hist, time.time() - t0


@torch.no_grad()
def score(p, N, rng, B=64, nblob=None, raw=False):
    """scenes held 60 ticks (one scene per sequence, settle window = first 30 ticks, so big eyes have time); scored on ticks 30-59"""
    x, y, th, s, _, nb = scenes(B, 60, N, rng, hold=(60, 61), fixed_n=nblob)
    o = (x - x.mean(-1, keepdim=True)) if raw else E.run(p, x); a = E.arrow(o)[:, 30:]; th, s = th[:, 30:], s[:, 30:]
    ang = torch.atan2(a[..., 1], a[..., 0]); L = a.norm(dim=-1)
    if nblob == 0: return dict(len_dark=float(L.mean()))
    err = E.angdiff(ang, th).abs() * 180 / math.pi
    return dict(err_med=float(err.median()), within15=float((err < 15).float().mean()), within45=float((err < 45).float().mean()),
                len_med=float(L.median()), len_over_s=float((L / s.clamp(min=1e-3)).median()))


def tests(p, raw=False, seed=0):
    ev = {}
    for N in (6, 8, 12, 16, 24, 32):
        for nb in (0, 1, 2, 3): ev[f'N{N}_b{nb}'] = score(p, N, np.random.default_rng(1000 * N + nb), nblob=nb, raw=raw)
    return ev


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        res = dict(raw=tests(None, raw=True))
        for sd in (1, 2, 3):
            fn = f'bearing_s{sd}{SUF}'
            if os.path.exists(f'{HERE}/runs/{fn}.pt'): res[f's{sd}'] = tests(E.load(fn, sd))
        for k, ev in res.items():
            print(k, ' | '.join(f"N{N}: 1 blob {ev[f'N{N}_b1']['err_med']:.0f}deg ({ev[f'N{N}_b1']['within15']:.2f}) len {ev[f'N{N}_b1']['len_over_s']:.2f}, 2 blobs {ev[f'N{N}_b2']['err_med']:.0f}deg ({ev[f'N{N}_b2']['within15']:.2f}), dark {ev[f'N{N}_b0']['len_dark']:.2f}" for N in (6, 8, 12, 16, 24, 32)), flush=True)
        fn = f'{HERE}/results/bearing_test{SUF}.json'
        while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
        json.dump(res, open(fn, 'w'), indent=1); return
    p, hist, sec = train(); ev = tests(p)
    for k, v in ev.items(): print(f'bearing s{SEED}{SUF}', k, {a: round(b, 3) for a, b in v.items()}, flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, n_train=NTRAIN, nmix=NMIX, mirror=E.MIRROR, hist=hist, test=ev, minutes=sec / 60), open(f'{HERE}/results/bearing_s{SEED}{SUF}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
