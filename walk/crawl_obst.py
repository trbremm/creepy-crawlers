"""Obstacles for the target-seeking crawler (owner's request, LOG 2026-12-02).  SEED=1 INIT=runs/target_legg_6_1.npz python crawl_obst.py
World: a target D metres away at some bearing, and NOBS round obstacles (radius 1 to 2.5 m) scattered over the field.
The body (a disc of radius RB round its centre) cannot enter an obstacle: it is pushed back to the surface, so a head-on
approach gets stuck and a glancing one slides round slowly. Legs pass over obstacles (toy world).
Senses, both per leg and local:
  target    as in crawl_target.py: bearing of the target / 90 degrees, times the leg's side.
  feeler    how close this leg's FOOT is to the nearest obstacle surface: clip(1 - distance / RANGE, 0, 1). 0 = nothing within RANGE.
            A left foot is nearer to an obstacle on the left, so the two sides get different values. No side label is given.
Rule `lego` (33 parameters) = legg (28) + 5: the feeler adds to the phase rate (1), to the two joint outputs (2) and scales
the size of the swing and lift oscillation (2). The 5 start at zero, so an INIT legg rule first behaves exactly as trained.
Fitness = metres gained towards the target minus PEN (10) metres per second spent touching an obstacle, mean over K bearings, a fresh random field per bearing and generation.
Env: SEED, INIT (a target_legg npz, or empty = from scratch), GENS (150), POP (64), LEGS (6), STEPS (300), K (3), NOBS (30), TAG.
Test (20 fields per bearing, 8 bearings): gain, share of steps touching an obstacle; the same with the feeler switched off;
and the same rule in an empty field. Outputs runs/obst_lego_<legs>_<seed><tag>.npz, results/obst_....json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_target import LegGain, wrap, BEAR
E = os.environ.get
RB, RANGE, FIELD = 1.0, 3.0, 38.0
PEN = float(E('PEN', '10'))    # fitness loses PEN metres for every second the body touches an obstacle


class LegObst(LegGain):
    def __init__(self, n_legs=None): super().__init__(); self.n = 33

    def init(self, rng): return np.concatenate([super().init(rng), np.zeros(5)])

    def reset(self, theta, rng, env): super().reset(theta, rng, env); self.Fo, self.Wo, self.Go = theta[28], theta[29:31], theta[31:33]

    def act(self, leg, body, cmd=0.0, feel=None):
        n = len(leg); c = cmd * self.side; o = np.zeros(n) if feel is None else feel
        f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp + self.Fo * o)) + 2 * np.pi * coup) * crawl.DT
        osc = np.stack([np.cos(self.phi), np.sin(self.phi)], 1) @ self.W[:, :2].T * (1 + c[:, None] * self.G + o[:, None] * self.Go)
        rest = np.concatenate([leg, c[:, None], np.ones((n, 1))], 1) @ self.W[:, 2:].T
        return np.tanh(osc + rest + o[:, None] * self.Wo)


def field(rng, T, nobs):
    """nobs discs (x, y, r) inside FIELD metres of the start, none covering the start or the target."""
    out = []
    while len(out) < nobs:
        a, d, r = rng.uniform(0, 2 * np.pi), FIELD * np.sqrt(rng.uniform()), rng.uniform(1.0, 2.5); c = d * np.array([np.cos(a), np.sin(a)])
        if d > r + RB + 2.5 and np.hypot(*(c - T)) > r + 3: out.append((c[0], c[1], r))
    return np.array(out).reshape(-1, 3)


FREEZE = int(E('FREEZE', '0'))
FEEL = E('FEEL', 'foot')    # foot = nearness of the leg's foot to an obstacle (first runs, not used by any trained rule);
RAYA, RAYL = np.deg2rad(float(E('RAYA', '12'))), float(E('RAYL', '6'))   # ray = a whisker from the leg's hip, pointing forward and RAYA degrees to the leg's own side, RAYL metres long


def feelers(env, obs):
    c, s = np.cos(env.th), np.sin(env.th); R = np.array([[c, s], [-s, c]])
    if not len(obs): return np.zeros(env.n)
    if FEEL == 'ray':        # value = 1 - (distance along the whisker to the first obstacle, grown by 0.8 body radii) / RAYL; 0 if it hits nothing
        p = env.pos + env.hip @ R; a = env.th + env.side * RAYA; u = np.stack([np.cos(a), np.sin(a)], 1)
        w = obs[None, :, :2] - p[:, None, :]; rr = (obs[:, 2] + 0.8 * RB)[None, :]; pr = (w * u[:, None, :]).sum(2); disc = rr ** 2 - (w ** 2).sum(2) + pr ** 2
        t = np.where(disc >= 0, pr - np.sqrt(np.maximum(disc, 0)), np.inf); t = np.where((disc >= 0) & (pr + np.sqrt(np.maximum(disc, 0)) > 0), np.maximum(t, 0), np.inf)
        return np.clip(1 - t.min(1) / RAYL, 0, 1) * env.alive
    ft = env.pos + env.feet() @ R
    d = np.hypot(ft[:, None, 0] - obs[None, :, 0], ft[:, None, 1] - obs[None, :, 1]) - obs[None, :, 2]
    return np.clip(1 - d.min(1) / RANGE, 0, 1) * env.alive


def rollout(ctrl, theta, seed, bearing, n_legs=6, steps=300, D=40.0, nobs=30, feel=True, dead=(), record=False, obs=None):
    env = crawl.Crawler(n_legs); env.alive[list(dead)] = False; leg, body = env.reset(int(seed)); rng = np.random.default_rng(int(seed) + 1)
    ctrl.reset(theta, rng, env); T = D * np.array([np.cos(bearing), np.sin(bearing)])
    if obs is None: obs = field(np.random.default_rng(int(seed) + 2), T, nobs)
    touch, tr = 0, []
    for t in range(steps):
        d = T - env.pos; cmd = float(np.clip(wrap(np.arctan2(d[1], d[0]) - env.th) / (np.pi / 2), -1, 1))
        o = feelers(env, obs); leg, body, info = env.step(ctrl.act(leg, body, cmd, o if feel else None)); hit = False
        if len(obs):
            v = env.pos - obs[:, :2]; dist = np.hypot(v[:, 0], v[:, 1]); j = int(np.argmin(dist - obs[:, 2]))
            if dist[j] < obs[j, 2] + RB: env.pos = obs[j, :2] + v[j] / max(dist[j], 1e-9) * (obs[j, 2] + RB); hit = True
        touch += hit
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), ctrl.phi.copy(), o.copy(), hit))
    gain = float(D - np.hypot(*(T - env.pos))); out = dict(gain=gain, touch=touch / steps, fit=gain - PEN * touch * crawl.DT)
    if record: out.update(trace=tr, env=env, target=T, obs=obs)
    return out


def test(theta, n_legs, steps, nobs, feel=True, seeds=range(200_000, 200_020), dead=()):
    ctrl = LegObst(); r = [rollout(ctrl, theta, s * 10 + j, np.deg2rad(b), n_legs, steps, nobs=nobs, feel=feel, dead=dead) for j, b in enumerate(BEAR) for s in seeds]
    return dict(gain=float(np.mean([q['gain'] for q in r])), touch=float(np.mean([q['touch'] for q in r])), stuck=float(np.mean([q['touch'] > 0.25 for q in r])), n=len(r))


def main():
    seed, init, gens, pop = int(E('SEED', '1')), E('INIT', ''), int(E('GENS', '150')), int(E('POP', '64'))
    L, steps, K, nobs, tag, sigma, lr = int(E('LEGS', '6')), int(E('STEPS', '300')), int(E('K', '3')), int(E('NOBS', '30')), E('TAG', ''), 0.1, 0.05
    ctrl = LegObst(); rng = np.random.default_rng(seed + 500); theta = ctrl.init(rng); n = ctrl.n
    if init: theta = np.concatenate([np.load(f'{HERE}/{init}', allow_pickle=True)['theta'][:28], np.zeros(5)])
    name = f"obst_lego_{L}_{seed}{'_ft' if init else ''}{'_ray' if FEEL == 'ray' else ''}{'_ctl' if FREEZE else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(seed=seed, init=init, gens=gens, pop=pop, legs=L, steps=steps, K=K, nobs=nobs, sigma=sigma, lr=lr, pen=PEN, feel=FEEL, nparams=n, bellyscale=crawl.BSCALE); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    start = dict(with_feeler=test(theta, L, steps, nobs, seeds=range(200_000, 200_005)))           # the starting rule in the obstacle field
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, L, steps, nobs, seeds=range(100_000, 100_002)); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  gain {s['gain']:6.2f} m  touching {s['touch']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n))
        if FREEZE: eps[:, 28:] = 0          # control (REVIEW 07:55): the 5 feeler weights stay zero, same penalty
        cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        bs = np.random.default_rng(gseed + 5).uniform(-np.pi, np.pi) + 2 * np.pi * np.arange(K) / K
        F = np.array([np.mean([rollout(ctrl, th, gseed + j, b, L, steps, nobs=nobs)['fit'] for j, b in enumerate(bs)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind='lego', legs=L)
    out = dict(start=start, obstacles=test(theta, L, steps, nobs), feeler_off=test(theta, L, steps, nobs, feel=False), empty_field=test(theta, L, steps, 0),
               dense=test(theta, L, steps, 2 * nobs, seeds=range(200_000, 200_005)), legs_8=test(theta, 8, steps, nobs, seeds=range(200_000, 200_005)),
               legs_12=test(theta, 12, steps, nobs, seeds=range(200_000, 200_005)))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} gain {q['gain']:.1f} m, touching {q['touch']:.0%}, stuck {q['stuck']:.0%}" for k, q in out.items() if k != 'start') + f"; start {start['with_feeler']['gain']:.1f}; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
