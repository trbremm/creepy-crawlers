"""Effort law gain school (log 2026-12-09 effort): the walk board and its gains stay frozen (gains_walk_s3_r2 unless WALK_GAINS); only
the effort layer's numbers are learned by the same ES as biped/gainschool.py: how much slope and shortfall feed the effort (CS, CE) and how
E is wired into the board (up: KE_P lean, KE_A shorter steps; down: KE_PD, KE_AD; KE_V asked speed). LAM stays .94 (the trained cell's).
v1 (shortfall only, LAM and K learned; results/effort_gains_v1_s1.json) found no useful law: logged as a failure. The effort low-pass is the hand law with the cell's error (EKIND=noisy: gain .85-1, noise .03). Worlds: a ramp starting at x = 1 m (slope U(-8, 7) deg, a third flat), a
backpack load U(0, 10) kg on half, command U(0.3, 0.8) m/s, 12 s, exact sums one tick late with output noise (ADDER=noisy).
  SEED=1 GENS=40 python biped/effort_gains.py   -> biped/results/effort_gains_s<seed>.json"""
import os, sys, json, time, math
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run as RN, effort as EF

SEED, GENS, PAIRS = int(os.environ.get('SEED', '1')), int(os.environ.get('GENS', '40')), int(os.environ.get('PAIRS', '12'))
SIG, LR, NW, SECS = float(os.environ.get('SIG', '0.15')), float(os.environ.get('LR', '0.06')), int(os.environ.get('NW', '6')), float(os.environ.get('SECS', '12'))
ADD = os.environ.get('SCHOOL_ADDER', 'noisy'); WORKERS = int(os.environ.get('WORKERS', '4'))
WG = json.load(open(os.environ.get('WALK_GAINS', f'{HERE}/results/gains_walk_s3_r2.json')))['gains']
BASE = dict(CS=5.0, CE=0.3, KE_P=0.6, KE_A=0.4, KE_PD=0.6, KE_AD=0.2, KE_V=0.3)          # LAM fixed at .94 (the cell's)
LOGIT = set(); KEYS = list(BASE)


def decode(th):
    g = {}
    for i, k in enumerate(KEYS):
        if k in LOGIT: z = math.log(BASE[k] / (1 - BASE[k])) + th[i]; g[k] = 1 / (1 + math.exp(-z))
        else: g[k] = BASE[k] * math.exp(th[i])
    return g


class Ramp:
    def __init__(self, th, x0=1.0): self.th, self.x0 = th, x0
    def __call__(self, x): return self.th if x > self.x0 else 0.0


def episode(eg, wseed, slope_deg, load, cmd, adder=ADD, seed=1, m=1.0, kind='hand', secs=SECS, record=0, part=None):
    if kind == 'none': eg = dict(eg, KE_P=0.0, KE_A=0.0, KE_PD=0.0, KE_AD=0.0, KE_V=0.0)
    g = dict(WG, **{k: eg[k] for k in ('KE_P', 'KE_A', 'KE_PD', 'KE_AD', 'KE_V')})
    eff = None if kind == 'none' else EF.make(kind, eg, part=part, m=m, rng=np.random.default_rng(500 + wseed))
    return RN.episode('walk', adder, seed, m, wseed, secs, None, g, record=record, speed=cmd, slope=Ramp(math.radians(slope_deg)), load=load, effort=eff)


def score_one(a):
    eg, wseed, sl, ld, cmd = a
    r, _ = episode(eg, wseed, sl, ld, cmd, kind=os.environ.get('EKIND', 'noisy'))
    up = r['up_s'] / SECS
    return up - (1.0 if r['fell'] else 0) - 1.0 * r['track'] * up


def worlds(gen):
    rng = np.random.default_rng(SEED * 100_000 + gen); out = []
    for k in range(NW):
        sl = 0.0 if k % 3 == 0 else float(rng.uniform(-8, 7)); ld = float(rng.uniform(0, 10)) if k % 2 else 0.0
        out.append((int(rng.integers(1_000_000)), sl, ld, float(rng.uniform(0.3, 0.8))))
    return out


def fitness(pool, thetas, ws):
    jobs = [(decode(th), *w) for th in thetas for w in ws]
    return np.array(pool.map(score_one, jobs)).reshape(len(thetas), len(ws)).mean(1)


def main():
    rng = np.random.default_rng(SEED); th = np.zeros(len(KEYS)); m = np.zeros_like(th); v = np.zeros_like(th); hist = []; t0 = time.time()
    best = (-1e9, th.copy())
    with Pool(WORKERS) as pool:
        f_none = None
        for gen in range(GENS):
            ws = worlds(gen); eps = rng.standard_normal((PAIRS, len(KEYS)))
            f = fitness(pool, np.concatenate([th + SIG * eps, th - SIG * eps, th[None]]), ws); fp, fm, f0 = f[:PAIRS], f[PAIRS:2 * PAIRS], f[-1]
            ranks = np.argsort(np.argsort(np.concatenate([fp, fm]))) / (2 * PAIRS - 1) - 0.5
            grad = ((ranks[:PAIRS] - ranks[PAIRS:])[:, None] * eps).sum(0) / (PAIRS * SIG)
            m = 0.9 * m + 0.1 * grad; v = 0.999 * v + 0.001 * grad ** 2
            th = th + LR * (m / (1 - 0.9 ** (gen + 1))) / (np.sqrt(v / (1 - 0.999 ** (gen + 1))) + 1e-8)
            if gen % 4 == 3 or gen == GENS - 1:
                ev = worlds(10_000 + gen) + worlds(20_000 + gen); fe = float(fitness(pool, [th], ev)[0])
                if fe > best[0]: best = (fe, th.copy())
                hist.append(dict(gen=gen, f_center=round(float(f0), 4), f_eval=round(fe, 4)))
                print(f'effort s{SEED} gen {gen} centre {f0:.3f} eval {fe:.3f} best {best[0]:.3f} {decode(th)} {time.time() - t0:.0f}s', flush=True)
    g = decode(best[1]); os.makedirs(f'{HERE}/results', exist_ok=True)
    out = dict(seed=SEED, gains={k: round(float(x), 5) for k, x in g.items()}, best_eval=round(best[0], 4), hist=hist,
               school=dict(adder=ADD, gens=GENS, pairs=PAIRS, sig=SIG, lr=LR, worlds=NW, secs=SECS, walk_gains=os.environ.get('WALK_GAINS', 'gains_walk_s3_r2.json')),
               minutes=round((time.time() - t0) / 60, 1))
    path = f'{HERE}/results/effort_gains_s{SEED}{os.environ.get("TAG", "")}.json'; json.dump(out, open(path, 'w'), indent=1); print('wrote', path, out['gains'])


if __name__ == '__main__':
    main()
