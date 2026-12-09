"""School 3 of the fruit fly (log 2026-12-09 00:20): the WIRING GAINS for gusty air. Every part stays frozen; only the scalars on the joins
between parts move (the eye, flow, haltere, climb and turn gains and the hinge gains: fly.W). Evolution strategy on log-gains, antithetic
pairs, fitness = fruit - 2 x crashes per 10 s world under gusts of GUST x body weight. Schooled on the fast stand-in board (exact adders,
perfect eye, exact brake if BRAKE=exact) in training worlds 900+ (the test worlds are 500-509); then tested with the trained parts.
  SEED=1 python fly/gainschool.py       -> fly/results/gains<VER>_s<seed>.json (history and the final gains)
VER=_v2 (log 2026-12-09, after v1 failed: its steps were divided by the spread of the scores, so pure noise still moved the gains a
full step): plain finite-difference steps, 8 worlds x 20 s per score, gains kept within 1/3x-3x of the start (the adders were schooled on
arrows up to 0.5), and the centre scored every 3 iterations on 8 fixed validation worlds (950-957); the best-validated gains are kept.
Use: GAINS=fly/results/gains_s1.json python fly/fly.py eval   (fly.py reads the gains from that file)"""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fly as F
VER = os.environ.get('VER', '')
SEED, ITERS, PAIRS, SIG, LR = int(os.environ.get('SEED', '1')), int(os.environ.get('ITERS', '30')), int(os.environ.get('PAIRS', '8')), 0.1, float(os.environ.get('LR', '0.05'))
NW, SECS, GUSTV, PROCS = int(os.environ.get('NW', '4')), float(os.environ.get('SECS', '10')), float(os.environ.get('GUST', '0.3')), int(os.environ.get('PROCS', '4'))
KEYS = ['GE', 'GF', 'GH', 'KP', 'KR', 'GZ', 'GV', 'KZ', 'GY', 'GR', 'KY']
BRK = os.environ.get('BRAKE') or None
VAL = list(range(950, 958))


def fitness(args):
    gains, worlds = args; F.W.update(gains); F.GUST = GUSTV; tot = 0.0
    for w in worlds:
        r, _ = F.world(F.make('exact', 1, 1.0, 'perfect', 0, BRK), w, SECS); tot += r['eaten'] - 2 * r['crashes']
    return tot / len(worlds)


def main():
    rng = np.random.default_rng(SEED); x = np.log(np.array([F.W[k] for k in KEYS])); x0 = x.copy(); hist = []; t0 = time.time(); best = (-1e9, x.copy())
    with Pool(PROCS) as pool:
        for it in range(ITERS):
            worlds = [900 + int(v) for v in rng.integers(0, 10000, NW)]; eps = rng.standard_normal((PAIRS, len(KEYS)))
            cand = [x + SIG * e for e in eps] + [x - SIG * e for e in eps] + [x]
            fit = pool.map(fitness, [(dict(zip(KEYS, np.exp(c).tolist())), worlds) for c in cand])
            fp, fm, f0 = np.array(fit[:PAIRS]), np.array(fit[PAIRS:2 * PAIRS]), fit[-1]
            d = fp - fm
            if VER == '_v2':
                g = (d[:, None] * eps).sum(0) / (2 * PAIRS * SIG); x = np.clip(x + LR * g, x0 - np.log(3), x0 + np.log(3))
            else: g = (d[:, None] * eps).sum(0) / (PAIRS * SIG * (d.std() + 1e-6)); x = x + LR * g
            row = dict(it=it, f_centre=round(f0, 3), f_mean=round(float(np.mean(fit)), 3), gains={k: round(float(v), 5) for k, v in zip(KEYS, np.exp(x))})
            if VER == '_v2' and (it % 3 == 2 or it == ITERS - 1):
                val = float(np.mean(pool.map(fitness, [(dict(zip(KEYS, np.exp(x).tolist())), [w]) for w in VAL]))); row['val'] = round(val, 3)
                if val > best[0]: best = (val, x.copy())
            hist.append(row)
            print(f'gains{VER} s{SEED} it {it} centre {f0:.2f} mean {np.mean(fit):.2f} val {row.get("val", "-")} {time.time() - t0:.0f}s', flush=True)
        if VER == '_v2':
            v0 = float(np.mean(pool.map(fitness, [(dict(zip(KEYS, np.exp(x0).tolist())), [w]) for w in VAL])))
            if v0 >= best[0]: best = (v0, x0.copy())
            x = best[1]; print(f'start gains val {v0:.2f}; best val {best[0]:.2f}', flush=True)
    out = dict(ver=VER or 'v1', best_val=best[0] if VER == '_v2' else None, seed=SEED, gust=GUSTV, brake=BRK, keys=KEYS, start={k: F.W[k] for k in KEYS}, gains={k: float(v) for k, v in zip(KEYS, np.exp(x))}, hist=hist,
               school=dict(iters=ITERS, pairs=PAIRS, sigma=SIG, lr=LR, worlds_per_eval=NW, secs=SECS, stand_in='exact adders, perfect eye'), minutes=round((time.time() - t0) / 60, 1))
    json.dump(out, open(f'{HERE}/results/gains{VER}_s{SEED}.json', 'w'), indent=1); print('final', out['gains'])


if __name__ == '__main__':
    main()
