"""Gain school for the biped boards (log 2026-12-09): the shelf adders stay frozen; only the WIRING gains of a board are learned, by an
evolution strategy (antithetic pairs, centred ranks, Adam), as fly/gainschool.py did for the fruit fly. Gains move on a log scale
(sign kept); offsets (P0, FOOT_MID, A0, Q_*) move additively.
The school uses exact sums one tick late with Gaussian output noise (ADDER=noisy, ANOISE, default 0.02 arrow), so the gains must
tolerate imprecise parts; fresh worlds and the real parts at 1/2x-3x density are the test (biped/evaluate.py).
  JOB=stand|walk SEED=1 GENS=60 python biped/gainschool.py   -> biped/results/gains_<job>_s<seed>.json"""
import os, sys, json, time, math
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run as RN, brain as BR

JOB, SEED, GENS, PAIRS = os.environ.get('JOB', 'stand'), int(os.environ.get('SEED', '1')), int(os.environ.get('GENS', '60')), int(os.environ.get('PAIRS', '12'))
SIG, LR, NW, SECS, FMAX = float(os.environ.get('SIG', '0.1')), float(os.environ.get('LR', '0.05')), int(os.environ.get('NW', '4')), float(os.environ.get('SECS', '8')), float(os.environ.get('FMAX', '150'))
ADD = os.environ.get('SCHOOL_ADDER', 'noisy'); WORKERS = int(os.environ.get('WORKERS', '4'))
import layers as LY
BASE = dict(BR.STAND if JOB == 'stand' else (BR.WALK if JOB == 'walk' else {k: v for k, v in LY.LAYERS.items() if k not in (('KH', 'DH', 'KK', 'DK', 'KA', 'DA_', 'KS', 'DS') if LY.JOINTS == 'shared' else ('K', 'D', 'GH', 'GK', 'GA', 'GS')) + ('GT', 'VMAX')
                                                                                   + (() if LY.ARMS else ('GS', 'KS', 'DS', 'ASW', 'AV', 'AP'))}))
if os.environ.get('INIT'): BASE.update(json.load(open(os.environ['INIT']))['gains'])
ADDITIVE = {'P0', 'FOOT_MID', 'A0', 'Q_STAND', 'Q_LIFT', 'LIFT', 'TMIN', 'TMAX', 'PUSH', 'PUSH_A', 'C_MIN', 'C_MAX', 'C_LIFT', 'ASW', 'AV', 'AP'}
ARMK = {'ASW', 'AV', 'AP'}
KEYS = [k for k in BASE]; SCALE = {k: (1.0 if k in ARMK else 0.1 if k in ADDITIVE else 1.0) for k in KEYS}  # arm gains act at a scale of ~1 (probe 12-09), not 0.1


def decode(th):
    g = {}
    for i, k in enumerate(KEYS):
        g[k] = BASE[k] + SCALE[k] * th[i] if k in ADDITIVE else BASE[k] * math.exp(th[i])
    return g


def score_one(args):
    g, wseed, push, speed = args
    sp = (lambda t, v=speed: v[0] if t < v[2] else v[1]) if speed else None
    r, _ = RN.episode(JOB, ADD, 1, 1.0, wseed, SECS, push, g, speed=sp)
    up = r['up_s'] / SECS
    if JOB == 'stand':
        return up - (0.5 if r['fell'] else 0) - 0.3 * min(abs(r['dist']), 2.0) - 0.01 * r['effort']
    return up - (0.5 if r['fell'] else 0) - 0.5 * r['track'] * up - 0.01 * r['effort'] + 0.2 * up * r['alt']


def worlds(gen):
    rng = np.random.default_rng(SEED * 100_000 + gen); out = []
    for k in range(NW):
        push = (float(rng.uniform(1.5, SECS - 2)), float(rng.uniform(-FMAX, FMAX)), 0.1) if JOB == 'stand' or k % 2 else None
        speed = None
        if JOB != 'stand':                                 # round 2: speeds 0-1.2 m/s, changed once mid-world (stopping included)
            v1, v2, tc = float(rng.choice([0.0, rng.uniform(0, 1.2)])), float(rng.choice([0.0, rng.uniform(0, 1.2)])), float(rng.uniform(2, SECS - 2))
            speed = (v1, v2, tc)
        out.append((int(rng.integers(1_000_000)), push, speed))
    return out


def fitness(pool, thetas, ws):
    jobs = [(decode(th), *w) for th in thetas for w in ws]
    sc = np.array(pool.map(score_one, jobs)).reshape(len(thetas), len(ws)); return sc.mean(1)


def main():
    rng = np.random.default_rng(SEED); th = np.zeros(len(KEYS)); m = np.zeros_like(th); v = np.zeros_like(th); hist = []; t0 = time.time()
    best = (-1e9, th.copy())
    with Pool(WORKERS) as pool:
        for gen in range(GENS):
            ws = worlds(gen); eps = rng.standard_normal((PAIRS, len(KEYS)))
            th_all = np.concatenate([th + SIG * eps, th - SIG * eps, th[None]])
            f = fitness(pool, th_all, ws); fp, fm, f0 = f[:PAIRS], f[PAIRS:2 * PAIRS], f[-1]
            ranks = np.argsort(np.argsort(np.concatenate([fp, fm]))) / (2 * PAIRS - 1) - 0.5
            grad = ((ranks[:PAIRS] - ranks[PAIRS:])[:, None] * eps).sum(0) / (PAIRS * SIG)
            m = 0.9 * m + 0.1 * grad; v = 0.999 * v + 0.001 * grad ** 2
            th = th + LR * (m / (1 - 0.9 ** (gen + 1))) / (np.sqrt(v / (1 - 0.999 ** (gen + 1))) + 1e-8)
            if gen % 5 == 4 or gen == GENS - 1:
                ev = worlds(10_000 + gen); fe = float(fitness(pool, [th], ev)[0])
                if fe > best[0]: best = (fe, th.copy())
                hist.append(dict(gen=gen, f_center=round(float(f0), 4), f_eval=round(fe, 4)))
                print(f'{JOB} s{SEED} gen {gen} centre {f0:.3f} eval {fe:.3f} best {best[0]:.3f} {time.time() - t0:.0f}s', flush=True)
    g = decode(best[1]); os.makedirs(f'{HERE}/results', exist_ok=True)
    out = dict(job=JOB, seed=SEED, gains={k: round(float(x), 5) for k, x in g.items()}, best_eval=round(best[0], 4), hist=hist,
               school=dict(adder=ADD, anoise=float(os.environ.get('ANOISE', '0.02')), gens=GENS, pairs=PAIRS, sig=SIG, lr=LR, worlds=NW, secs=SECS, fmax=FMAX),
               minutes=round((time.time() - t0) / 60, 1))
    path = f'{HERE}/results/gains_{JOB}_s{SEED}{os.environ.get("TAG", "")}.json'; json.dump(out, open(path, 'w'), indent=1); print('wrote', path, out['gains'])


if __name__ == '__main__':
    main()
