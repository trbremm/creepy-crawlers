"""A small "central nervous system" trained on a dot creature first, then plugged into the legs (owner's idea, LOG 2026-12-02).
  SEED=1 python brain.py            train the brain on the dot, then test it on the dot AND, unchanged, on the legged crawler
The dot creature: a point with a heading that moves for free. The brain gives one number, a turn command in [-1, 1].
The dot answers that command the way the trained 6-leg steering rule does (measured, results/legg_cmd_response.json, seed 3):
turn rate and speed are looked up from the command, with a short lag (TAU) because a gait does not change instantly.
Senses of the brain (5 numbers):
  two simple eyes, pointing 45 degrees left and right: brightness = (1 + cos(angle between the eye and the target)) / 2;
  three antennae, 25 degrees left, straight ahead, 25 degrees right, 6 m long: 1 - (distance to the first obstacle along it) / 6, 0 if none.
Brain: 5 inputs -> H (6) tanh units -> 1 tanh output = the turn command.  43 parameters.
World and score are those of crawl_obst.py: target 40 m away, 30 round obstacles, the body is pushed out of obstacles;
fitness = metres gained - PEN (10) m per second touching.
Transplant: the brain's output is fed, unchanged, into the command input of the frozen `legg` leg rule (the input that used
to carry "bearing of the target"). The legs were never trained with this brain and the brain never saw legs.
HEMI=1 (owner: two hemispheres, LOG 2026-12-03): the brain is two mirror-image halves sharing the same numbers. The left half sees the senses as
they are, the right half sees them mirrored (left and right swapped), and the turn command is (left half - right half) / 2. So whatever it does for
something on the left, it does the mirror image for the same thing on the right. Same 43 numbers. Files get the suffix _hemi.
Env: SEED, GENS (300), POP (64), K (4), H (6), STEPS (300), NOBS (30), TAG. Outputs runs/brain_<seed><tag>.npz, results/brain_<seed><tag>.json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, crawl_obst as co
from crawl_target import LegGain, wrap, BEAR
E = os.environ.get
DT, RB, TAU = crawl.DT, co.RB, 0.3
EYES, ANT, ANTL = np.deg2rad([45.0, -45.0]), np.deg2rad([25.0, 0.0, -25.0]), 6.0
CMD = np.array([0, 0.1, 0.25, 0.5, 0.75, 1.0]); YAW = np.array([0, 0.11, 0.43, 1.32, 1.52, 1.45]); SPD = np.array([5.67, 5.52, 4.99, 2.88, 2.24, 2.13])
PEN = float(E('PEN', '10'))
HEMI, MIRROR = int(E('HEMI', '0')), [1, 0, 4, 3, 2]


def senses(pos, th, T, obs, ant=True, eyes=True):
    d = T - pos; b = np.arctan2(d[1], d[0]) - th; e = (1 + np.cos(b - EYES)) / 2 if eyes else np.full(2, 0.5); a = np.zeros(3)
    if ant and len(obs):
        ang = th + ANT; u = np.stack([np.cos(ang), np.sin(ang)], 1); w = obs[None, :, :2] - pos[None, None, :]; rr = (obs[:, 2] + 0.8 * RB)[None, :]
        pr = (w * u[:, None, :]).sum(2); disc = rr ** 2 - (w ** 2).sum(2) + pr ** 2; sq = np.sqrt(np.maximum(disc, 0))
        t = np.where((disc >= 0) & (pr + sq > 0), np.maximum(pr - sq, 0), np.inf); a = np.clip(1 - t.min(1) / ANTL, 0, 1)
    return np.concatenate([e, a])


class Brain:
    def __init__(self, H=6): self.H = H; self.n = H * 5 + H + H + 1

    def init(self, rng): H = self.H; return np.concatenate([rng.standard_normal(H * 5) * 0.5, np.zeros(H), rng.standard_normal(H) * 0.5, [0.0]])

    def half(self, theta, x):
        H = self.H; W1 = theta[:H * 5].reshape(H, 5); return float(np.tanh(theta[H * 6:H * 7] @ np.tanh(W1 @ x + theta[H * 5:H * 6]) + theta[-1]))

    def act(self, theta, x, hemi=None):
        if (HEMI if hemi is None else hemi): return (self.half(theta, x) - self.half(theta, x[MIRROR])) / 2
        return self.half(theta, x)


def bearing_rule(pos, th, T): d = T - pos; return float(np.clip(wrap(np.arctan2(d[1], d[0]) - th) / (np.pi / 2), -1, 1))     # what the legs were trained with


def push_out(pos, obs):
    if not len(obs): return pos, False
    v = pos - obs[:, :2]; dist = np.hypot(v[:, 0], v[:, 1]); j = int(np.argmin(dist - obs[:, 2]))
    if dist[j] < obs[j, 2] + RB: return obs[j, :2] + v[j] / max(dist[j], 1e-9) * (obs[j, 2] + RB), True
    return pos, False


def run(brain, theta, seed, bearing, body='dot', legs=None, n_legs=6, steps=300, D=40.0, nobs=30, ant=True, eyes=True, record=False):
    """body = 'dot' or 'legs' (legs = parameters of a legg rule). theta = None -> the plain bearing rule instead of the brain."""
    T = D * np.array([np.cos(bearing), np.sin(bearing)]); obs = co.field(np.random.default_rng(int(seed) + 2), T, nobs) if nobs else np.zeros((0, 3))
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    pos, th, c, touch, tr = np.zeros(2), 0.0, 0.0, 0, []
    for t in range(steps):
        u = bearing_rule(pos, th, T) if theta is None else brain.act(theta, senses(pos, th, T, obs, ant, eyes))
        if body == 'dot':
            c += (u - c) * DT / TAU; a = abs(c); th += np.sign(c) * np.interp(a, CMD, YAW) * DT; pos = pos + np.interp(a, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th = env.pos, env.th
        pos, hit = push_out(pos, obs); touch += hit
        if body == 'legs': env.pos = pos
        if record: tr.append((pos.copy(), th, u, hit) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
    gain = float(D - np.hypot(*(T - pos))); out = dict(gain=gain, touch=touch / steps, fit=gain - PEN * touch * DT)
    if record: out.update(trace=tr, obs=obs, target=T, env=env if body == 'legs' else None)
    return out


def test(brain, theta, seeds=range(200_000, 200_020), **kw):
    r = [run(brain, theta, s * 10 + j, np.deg2rad(b), **kw) for j, b in enumerate(BEAR) for s in seeds]          # the same fields as crawl_obst.test
    return dict(gain=float(np.mean([q['gain'] for q in r])), touch=float(np.mean([q['touch'] for q in r])), stuck=float(np.mean([q['touch'] > 0.25 for q in r])), n=len(r))


def main():
    seed, gens, pop, K, H, steps, nobs, tag = int(E('SEED', '1')), int(E('GENS', '300')), int(E('POP', '64')), int(E('K', '4')), int(E('H', '6')), int(E('STEPS', '300')), int(E('NOBS', '30')), E('TAG', '')
    sigma, lr = 0.1, 0.05; brain = Brain(H); rng = np.random.default_rng(seed + 900); theta = brain.init(rng); n = brain.n; name = f"brain_{seed}{'_hemi' if HEMI else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(hemi=HEMI, seed=seed, gens=gens, pop=pop, K=K, H=H, steps=steps, nobs=nobs, pen=PEN, nparams=n); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 20 == 0:
            s = test(brain, theta, seeds=range(100_000, 100_003), steps=steps, nobs=nobs); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  dot: gain {s['gain']:6.2f} m  touching {s['touch']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        bs = np.random.default_rng(gseed + 5).uniform(-np.pi, np.pi) + 2 * np.pi * np.arange(K) / K
        F = np.array([np.mean([run(brain, th, gseed + j, b, steps=steps, nobs=nobs)['fit'] for j, b in enumerate(bs)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, H=H)
    kw = dict(steps=steps, nobs=nobs); s5 = range(200_000, 200_005)
    out = dict(dot=test(brain, theta, **kw), dot_antennae_off=test(brain, theta, ant=False, **kw), dot_bearing_rule=test(brain, None, **kw),
               dot_empty=test(brain, theta, steps=steps, nobs=0), dot_dense=test(brain, theta, steps=steps, nobs=2 * nobs))
    for ls in (1, 2, 3):                                                    # transplant into three independently trained sets of legs, unchanged
        legs = np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta']
        out[f'legs{ls}'] = test(brain, theta, body='legs', legs=legs, **kw); out[f'legs{ls}_antennae_off'] = test(brain, theta, body='legs', legs=legs, ant=False, seeds=s5, **kw)
        out[f'legs{ls}_bearing_rule'] = test(brain, None, body='legs', legs=legs, **kw); out[f'legs{ls}_empty'] = test(brain, theta, body='legs', legs=legs, seeds=s5, steps=steps, nobs=0)
        out[f'legs{ls}_dense'] = test(brain, theta, body='legs', legs=legs, seeds=s5, steps=steps, nobs=2 * nobs)
        for L2 in (8, 12): out[f'legs{ls}_{L2}legs'] = test(brain, theta, body='legs', legs=legs, n_legs=L2, seeds=s5, **kw)
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['gain']:.1f} m / {q['touch']:.0%} / stuck {q['stuck']:.0%}" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
