"""Plan A (REVIEW 2026-12-01 22:50): how learning the shared leg rule scales with body size.
  N=12 SEED=1 MODE=scratch python scale_crawl.py      train the plain 26-parameter leg rule from scratch on N legs
  N=12 SEED=1 MODE=tune    python scale_crawl.py      start from the reference rule runs/crawl_leg_6_<SEED>.npz (trained on 6 legs)
Same settings at every size: POP 64, SIGMA 0.1, LR 0.05, GENS (200), STEPS (300), one process. Fitness x - 0.5 |y|.
Every 10 generations the current rule is scored on 5 fixed seeds (distance and belly share) -> learning curve.
Wall time of the training generations is recorded (evaluation time excluded). Final test: 20 fresh seeds.
Run with BELLYSCALE=1 (belly drag proportional to the number of legs). Output results/scale_leg_<N>_<seed>_<mode>.json, runs/....npz."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crawl, crawl_es
E = os.environ.get


def ev(ctrl, theta, N, steps, seeds):
    r = [crawl_es.rollout(ctrl, theta, s, N, steps) for s in seeds]
    return dict(x=float(np.mean([q['x'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])), belly=float(np.mean([q['belly'] for q in r])), n=len(r))


def main():
    N, seed, mode, gens, pop, steps = int(E('N', '6')), int(E('SEED', '1')), E('MODE', 'scratch'), int(E('GENS', '200')), int(E('POP', '64')), int(E('STEPS', '300'))
    sigma, lr = 0.1, 0.05; ctrl = crawl_es.make('leg', N); rng = np.random.default_rng(seed + (1000 if mode == 'tune' else 0)); theta = ctrl.init(rng)
    if mode == 'tune': theta = np.load(f'{HERE}/runs/crawl_leg_6_{seed}.npz')['theta'].copy()
    name = f'scale_leg_{N}_{seed}_{mode}' + E('TAG', ''); n = ctrl.n
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(N=N, seed=seed, mode=mode, gens=gens, pop=pop, steps=steps, sigma=sigma, lr=lr, bellyscale=crawl.BSCALE); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, ttrain = np.zeros(n), np.zeros(n), 0.9, 0.999, [], 0.0
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = ev(ctrl, theta, N, steps, range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  {s['x']:6.2f} m  belly {s['belly']:4.0%}  train time {ttrain:5.0f}s", flush=True)
        if gen == gens: break
        t0 = time.time(); eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen
        F = np.array([crawl_es.rollout(ctrl, th, gseed, N, steps)['fit'] for th in cand]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8); ttrain += time.time() - t0
    test = ev(ctrl, theta, N, steps, range(200_000, 200_020))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind='leg', legs=N)
    json.dump(dict(config=cfg, history=hist, test=test, sec_per_gen=ttrain / gens), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: {test['x']:.1f} m, belly {test['belly']:.0%}, {ttrain / gens:.1f} s per generation", flush=True)


if __name__ == '__main__':
    main()
