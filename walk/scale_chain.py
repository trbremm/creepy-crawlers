"""Plan A for the legless chains (REVIEW 2026-12-01 22:50): how learning the shared 20-parameter segment rule scales with body length.
  BODY=worm N=24 SEED=1 MODE=scratch python scale_chain.py
  BODY=worm N=24 SEED=1 MODE=tune    python scale_chain.py     start from REF (default runs/chain_seg_<BODY>_12_<SEED>.npz, trained on 12 links)
Same settings at every length: POP 64, SIGMA 0.1, LR 0.05, GENS (150), STEPS (300), one process, curl-proof fitness (FITM=min).
Every 10 generations: score on 5 fixed seeds (curl-proof forward travel in body lengths). Training wall time excludes evaluations.
Final test: 20 fresh seeds + the measured wave (lag per link, lock, frequency). Output results/scale_seg_<body>_<N>_<seed>_<mode>.json, runs/....npz."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chain
E = os.environ.get


def ev(ctrl, theta, N, body, steps, seeds):
    r = [chain.rollout(ctrl, theta, s, N, body, steps) for s in seeds]
    return dict(x=float(np.mean([q['xmin'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])), n=len(r))


def main():
    body, N, seed, mode, gens, pop, steps = E('BODY', 'worm'), int(E('N', '12')), int(E('SEED', '1')), E('MODE', 'scratch'), int(E('GENS', '150')), int(E('POP', '64')), int(E('STEPS', '300'))
    sigma, lr = 0.1, 0.05; ctrl = chain.make('seg', N); rng = np.random.default_rng(seed + (1000 if mode == 'tune' else 0)); theta = ctrl.init(rng); ref = ''
    if mode == 'tune': ref = E('REF', f'runs/chain_seg_{body}_12_{seed}.npz'); theta = np.load(f'{HERE}/{ref}', allow_pickle=True)['theta'].copy()
    name = f'scale_seg_{body}_{N}_{seed}_{mode}' + E('TAG', ''); n = len(theta)
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(body=body, N=N, seed=seed, mode=mode, ref=ref, gens=gens, pop=pop, steps=steps, sigma=sigma, lr=lr, fitm=chain.FITM); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, ttrain = np.zeros(n), np.zeros(n), 0.9, 0.999, [], 0.0
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = ev(ctrl, theta, N, body, steps, range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  {s['x']:6.2f} body lengths  train time {ttrain:5.0f}s", flush=True)
        if gen == gens: break
        t0 = time.time(); eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen
        F = np.array([chain.rollout(ctrl, th, gseed, N, body, steps)['fit'] for th in cand]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8); ttrain += time.time() - t0
    test = dict(**ev(ctrl, theta, N, body, steps, range(200_000, 200_020)), **chain.wave('seg', theta, N, body))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind='seg', n=N, body=body)
    json.dump(dict(config=cfg, history=hist, test=test, sec_per_gen=ttrain / gens), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: {test['x']:.2f} body lengths, lag {test['lag']:.3f}, lock {test['lock']:.2f}, {ttrain / gens:.1f} s per generation", flush=True)


if __name__ == '__main__':
    main()
