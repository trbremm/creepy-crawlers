"""Careful ES on the OUTCOME for the two gate cells (SCHOOLS.md, careful ES; log 2026-12-09 decision volume). Everything else is frozen:
shelf eye, shelf hold, the scaffolds (hunger, fatigue, rest latch), the body. Only the flee and rest gate cells move.
sigma 0.005, Adam lr 0.002, PAIRS antithetic pairs, all candidates on the same NW training worlds per generation (drawn from 20000+),
density per generation drawn from 1x-3x (one draw shared by the candidates), score = mean points. Keep the best centre on a fixed
check set (128 worlds 30000-30127 at 1x and 2x), judged every CHECK generations. The test (decide/evaluate.py) uses worlds 9000+.
  SEED=4 V=_v2 python decide/es_select.py -> library/parts/gate_{flee,rest}_es<V>_s<SEED>.{pt,json}, decide/results/es<V>_s<SEED>.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import meadow as WD, choose as CH, lib
SEED, V = int(os.environ.get('SEED', '1')), os.environ.get('V', '')
GENS, PAIRS, NW, SIG, LR, CHECK = int(os.environ.get('GENS', '30')), int(os.environ.get('PAIRS', '8')), int(os.environ.get('NW', '48')), 0.005, 0.002, 5
KEYS = ['r', 'th', 'z', 'B', 'G', 'A', 'base']


def flat(p): return torch.cat([p[k].reshape(-1) for k in KEYS])


def unflat(v, like):
    out, i = {}, 0
    for k in KEYS:
        n = like[k].numel(); out[k] = v[i:i + n].reshape(like[k].shape).clone(); i += n
    out['r'] = out['r'].clamp(0.02, 0.98); out['z'] = out['z'].clamp(0.01, 0.99); return out


def score(pairs, worlds, m):
    """pairs: list of (flee part, rest part); -> mean points per candidate (same worlds for all)"""
    seeds = [w for _ in pairs for w in worlds]; b = CH.Brain(f'sel:a+b', min(SEED, 3), m, part=dict(groups=pairs))
    s = WD.run(b, seeds)['points'].reshape(len(pairs), len(worlds)); return s.mean(1)


def main():
    t0 = time.time(); rng = np.random.default_rng(SEED + 4242); torch.manual_seed(SEED)
    names = [f'gate_flee{V}_avg_s{SEED}', f'gate_rest{V}_avg_s{SEED}']; P0 = [lib.load(n) for n in names]
    x = [flat(p) for p in P0]; n0 = len(x[0]); X = torch.cat(x); like = P0
    mk = lambda v: (unflat(v[:n0], like[0]), unflat(v[n0:], like[1]))
    adam_m, adam_v = torch.zeros_like(X), torch.zeros_like(X); b1, b2 = 0.9, 0.999
    chk = list(range(30000, 30128))
    def check(v): return float(np.mean([score([mk(v)], chk, m)[0] for m in (1.0, 2.0)]))
    best = check(X); bestX = X.clone(); hist = [dict(gen=0, check=round(best, 3))]; print(f'es s{SEED} gen 0 check {best:.3f} {time.time() - t0:.0f}s', flush=True)
    for g in range(1, GENS + 1):
        worlds = [int(w) for w in rng.integers(20000, 29999, NW)]; m = float(rng.choice([1.0, 2.0, 3.0]))
        eps = torch.randn(PAIRS, len(X)); cands = [mk(X + SIG * e) for e in eps] + [mk(X - SIG * e) for e in eps] + [mk(X)]
        sc = score(cands, worlds, m); up, dn, c0 = sc[:PAIRS], sc[PAIRS:2 * PAIRS], sc[-1]
        d = torch.tensor((up - dn) / 2, dtype=torch.float32); grad = (d[:, None] * eps).mean(0) / SIG          # ascent direction
        adam_m = b1 * adam_m + (1 - b1) * grad; adam_v = b2 * adam_v + (1 - b2) * grad ** 2
        X = X + LR * (adam_m / (1 - b1 ** g)) / (torch.sqrt(adam_v / (1 - b2 ** g)) + 1e-8)
        row = dict(gen=g, m=m, centre=round(float(c0), 3), cand_mean=round(float(sc[:-1].mean()), 3), spread=round(float(sc[:-1].std()), 3))
        if g % CHECK == 0:
            c = check(X); row['check'] = round(c, 3)
            if c > best: best, bestX = c, X.clone(); row['kept'] = True
        hist.append(row); print(f'es s{SEED} {json.dumps(row)} {time.time() - t0:.0f}s', flush=True)
    for nm, p, job in zip(names, mk(bestX), ('flee', 'rest')):
        meta = lib.meta(nm); meta.update(name=None, job=f'gate_{job}', school=dict(script='decide/es_select.py', start=nm, env=dict(SEED=SEED, V=V, GENS=GENS, PAIRS=PAIRS, NW=NW, SIG=SIG, LR=LR),
                     judge='meadow points, careful ES, keep best on check worlds 30000-30127 at 1x and 2x', hist=hist), ready=None, bar='meadow points on fresh worlds (decide/evaluate.py)',
                     scores=dict(check_start=hist[0]['check'], check_best=round(best, 3)))
        meta.pop('name'); lib.save(f'gate_{job}_es{V}_s{SEED}', p, meta)
    json.dump(dict(names=names, hist=hist, best=best, minutes=round((time.time() - t0) / 60, 1)), open(f'{HERE}/results/es{V}_s{SEED}.json', 'w'), indent=1)
    print(f'es{V} s{SEED}: check {hist[0]["check"]} -> {best:.3f} ({(time.time() - t0) / 60:.1f} min)', flush=True)


if __name__ == '__main__':
    main()
