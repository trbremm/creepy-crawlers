"""School 3 of the fruit fly (log 2026-12-09 00:20): the WIRING GAINS for gusty air. Every part stays frozen; only the scalars on the joins
between parts move (the eye, flow, haltere, climb and turn gains and the hinge gains: fly.W). Evolution strategy on log-gains, antithetic
pairs, fitness = fruit - 2 x crashes per 10 s world under gusts of GUST x body weight. Schooled on the fast stand-in board (exact adders,
perfect eye, exact brake if BRAKE=exact) in training worlds 900+ (the test worlds are 500-509); then tested with the trained parts.
  SEED=1 python fly/gainschool.py       -> fly/results/gains_s<seed>.json (history and the final gains)
Use: GAINS=fly/results/gains_s1.json python fly/fly.py eval   (fly.py reads the gains from that file)"""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fly as F
SEED, ITERS, PAIRS, SIG, LR = int(os.environ.get('SEED', '1')), int(os.environ.get('ITERS', '30')), int(os.environ.get('PAIRS', '8')), 0.1, 0.05
NW, SECS, GUSTV, PROCS = int(os.environ.get('NW', '4')), float(os.environ.get('SECS', '10')), float(os.environ.get('GUST', '0.3')), int(os.environ.get('PROCS', '4'))
KEYS = ['GE', 'GF', 'GH', 'KP', 'KR', 'GZ', 'GV', 'KZ', 'GY', 'GR', 'KY']
BRK = os.environ.get('BRAKE') or None


def fitness(args):
    gains, worlds = args; F.W.update(gains); F.GUST = GUSTV; tot = 0.0
    for w in worlds:
        r, _ = F.world(F.make('exact', 1, 1.0, 'perfect', 0, BRK), w, SECS); tot += r['eaten'] - 2 * r['crashes']
    return tot / len(worlds)


def main():
    rng = np.random.default_rng(SEED); x = np.log(np.array([F.W[k] for k in KEYS])); hist = []; t0 = time.time()
    with Pool(PROCS) as pool:
        for it in range(ITERS):
            worlds = [900 + int(v) for v in rng.integers(0, 10000, NW)]; eps = rng.standard_normal((PAIRS, len(KEYS)))
            cand = [x + SIG * e for e in eps] + [x - SIG * e for e in eps] + [x]
            fit = pool.map(fitness, [(dict(zip(KEYS, np.exp(c).tolist())), worlds) for c in cand])
            fp, fm, f0 = np.array(fit[:PAIRS]), np.array(fit[PAIRS:2 * PAIRS]), fit[-1]
            d = fp - fm; g = (d[:, None] * eps).sum(0) / (PAIRS * SIG * (d.std() + 1e-6)); x = x + LR * g
            hist.append(dict(it=it, f_centre=round(f0, 3), f_mean=round(float(np.mean(fit)), 3), gains={k: round(float(v), 5) for k, v in zip(KEYS, np.exp(x))}))
            print(f'gains s{SEED} it {it} centre {f0:.2f} mean {np.mean(fit):.2f} {time.time() - t0:.0f}s', flush=True)
    out = dict(seed=SEED, gust=GUSTV, brake=BRK, keys=KEYS, start={k: F.W[k] for k in KEYS}, gains={k: float(v) for k, v in zip(KEYS, np.exp(x))}, hist=hist,
               school=dict(iters=ITERS, pairs=PAIRS, sigma=SIG, lr=LR, worlds_per_eval=NW, secs=SECS, stand_in='exact adders, perfect eye'), minutes=round((time.time() - t0) / 60, 1))
    json.dump(out, open(f'{HERE}/results/gains_s{SEED}.json', 'w'), indent=1); print('final', out['gains'])


if __name__ == '__main__':
    main()
