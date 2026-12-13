"""Control for the speed-constancy reading (log 2026-12-12 22:35): if the texture-dependent gain of the eye is what limits steadying, the
same hand integrator on the same eye should steady much better in a drum whose textures all have ONE spatial frequency (constant gain).
  KIND=grating3 python -B vision/constancy_control.py   -> results/constancy_control_<kind>.json
KIND: mixed (the usual drum), gratingK (a single cosine of K cycles per eye, random phase and contrast)."""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import motion as MO, steady as ST
KIND = os.environ.get('KIND', 'grating3'); _tex = MO.texture


def texture(N, rng, kind):
    if KIND.startswith('grating'):
        k = int(KIND[7:]); x = np.arange(N); p = rng.uniform(0, 2 * math.pi); a = rng.uniform(0.5, 1.0)
        return lambda sh: a * np.cos(2 * math.pi * k * (x - sh) / N + p)
    return _tex(N, rng, kind)


MO.texture = texture


def main():
    import drum as DR
    pf = torch.load(f'{HERE}/runs/eff_fwd_s1.pt'); res = []
    # eye gain spread under this texture kind (held turn +-0.2, 64 drums)
    B, T = 64, 160; rng = np.random.default_rng(21); D = DR.Drum(B, 12, 2.0, 's1', rng); d = np.full((B, T), 0.2, np.float32); d[B // 2:] = -0.2; F = []
    for t in range(T): F.append(D.step(np.zeros(B), d[:, t])[0])
    resp = (np.stack(F, 1)[:, 30:110] * np.sign(d[:, :1])).mean(1); spread = dict(mean=float(resp.mean()), sd=float(resp.std()), cv=float(resp.std() / resp.mean()))
    print('eye response', spread, flush=True)
    rng = np.random.default_rng(31); d, c = ST.episodes(32, rng); _, W0, _ = ST.board(None, pf, np.zeros_like(d), c)
    for a in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        for tau in (1.0, 3.0, 10.0):
            V, W, U = ST.board(None, pf, d, c, hand=(a, tau)); s = ST.score(V, W, d, c, W0); s['wobble'] = ST.wobble(None, pf, 32, hand=(a, tau)); s.update(a=a, tau=tau); res.append(s)
            print({k: round(v, 3) for k, v in s.items()}, flush=True)
    best = min([s for s in res if 0.85 <= s['kept'] <= 1.2] or res, key=lambda s: s['slip'])
    print('best', best); json.dump(dict(kind=KIND, eye_response=spread, grid=res, best=best), open(f'{HERE}/results/constancy_control_{KIND}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
