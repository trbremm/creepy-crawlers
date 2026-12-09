"""Gain school for the choice dial (decide/dial.py): careful ES on the 6 urge numbers only (URGE: forage a0 + a1 hunger, flee b1 fear,
rest c1 fatigue + c2 held - c3 hunger). Everything else frozen (eyes, hold, two-way dial, drive counters). Log 2026-12-09 15:36.
Antithetic pairs, sigma SIG (absolute), Adam LR, candidates side by side on the same NW training worlds (20000+) per generation, density
per generation from 1x-3x; keep the best centre on check worlds 30000-30127 at 1x and 2x (every CHECK gens). Test: decide/evaluate.py (9000+).
  SEED=1 python decide/dial_es.py -> decide/results/dial_es_s<SEED>.json (best urges; use as URGE=...)"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('DRIVES', 'chain')
import meadow as WD, choose as CH
SEED = int(os.environ.get('SEED', '1')); os.environ.setdefault('DPART', f'twoway_s{SEED}')
GENS, PAIRS, NW, SIG, LR, CHECK = int(os.environ.get('GENS', '14')), int(os.environ.get('PAIRS', '4')), int(os.environ.get('NW', '64')), float(os.environ.get('SIG', '0.1')), float(os.environ.get('LR', '0.05')), 2
WHAT = os.environ.get('WHAT', 'urge')    # urge: the 6 urge strengths; plast: the 5 plastic-link rule numbers (eta, lam, a, b, c), urges fixed (URGE); fplast: the same rule on the eye -> fear link
X0 = np.array([float(x) for x in os.environ.get('URGE', '0.4,1,3,1,0.5,0.5').split(',')]) if WHAT == 'urge' else np.array([float(x) for x in os.environ.get('PLAST0', '0.05,0.02,0,0,0').split(',')])
NP = len(X0); LO = np.array([0.0] * NP) if WHAT == 'urge' else np.array([0.0, 0.002, -6, -6, -6]); HI = np.array([6.0] * NP) if WHAT == 'urge' else np.array([1.0, 0.5, 6, 6, 6])


def score(cands, worlds, m):
    C = np.asarray(cands); seeds = [w for _ in C for w in worlds]
    b = CH.Brain('dial', SEED, m, part={WHAT: np.repeat(C, len(worlds), 0)})
    return WD.run(b, seeds)['points'].reshape(len(C), len(worlds)).mean(1)


def main():
    rng = np.random.default_rng(SEED); X = X0.copy(); t0 = time.time(); mA = np.zeros(NP); vA = np.zeros(NP)
    chk = list(range(30000, 30128)); check = lambda x: float(np.mean([score([x], chk, m)[0] for m in (1.0, 2.0)]))
    best = check(X); bestX = X.copy(); hist = [dict(gen=0, check=round(best, 3), x=X.round(3).tolist())]; print(f'dial es s{SEED} gen 0 check {best:.3f}', flush=True)
    for g in range(1, GENS + 1):
        eps = rng.standard_normal((PAIRS, NP)); C = np.concatenate([X + SIG * eps, X - SIG * eps]); m = float(rng.choice([1.0, 2.0, 3.0]))
        worlds = list(range(20000 + g * NW, 20000 + (g + 1) * NW)); s = score(C, worlds, m)
        r = (s[:PAIRS] - s[PAIRS:]); grad = (r[:, None] * eps).mean(0) / SIG / max(np.std(s), 1e-3)
        mA = 0.9 * mA + 0.1 * grad; vA = 0.999 * vA + 0.001 * grad ** 2; X = np.clip(X + LR * mA / (np.sqrt(vA / (1 - 0.999 ** g)) + 1e-8) / (1 - 0.9 ** g), LO, HI)
        row = dict(gen=g, m=m, mean=round(float(s.mean()), 3), x=X.round(3).tolist())
        if g % CHECK == 0:
            c = check(X); row['check'] = round(c, 3)
            if c > best: best, bestX = c, X.copy()
        hist.append(row); print(f'dial es s{SEED} {json.dumps(row)} {time.time() - t0:.0f}s', flush=True)
    res = dict(seed=SEED, dpart=os.environ['DPART'], x0=X0.tolist(), best=bestX.round(4).tolist(), check_start=hist[0]['check'], check_best=round(best, 3), hist=hist,
               settings=dict(GENS=GENS, PAIRS=PAIRS, NW=NW, SIG=SIG, LR=LR), minutes=round((time.time() - t0) / 60, 1))
    res['what'] = WHAT; json.dump(res, open(os.path.join(HERE, 'results', f'dial_es{"" if WHAT == "urge" else "_" + WHAT}_s{SEED}.json'), 'w'), indent=1); print('best', bestX.round(3).tolist(), best, flush=True)


if __name__ == '__main__':
    main()
