"""Run away from a threat while going for a target (owner's request, LOG 2026-12-02).  SEED=1 INIT=runs/target_legg_6_1.npz python crawl_flee.py
World: a target D metres away (as in crawl_target.py) and one threat that starts 8-14 m away in a random direction and
chases the crawler at VT m/s (3.5; a good crawler does about 5). If the threat comes within CATCH (1.5 m) the crawler is
caught: the episode stops there.
Senses per leg, all local numbers: the target bearing (as before, sided), and two threat numbers that fade with distance
(near = clip(1 - distance / 15 m, 0, 1)):  side-ness = sin(bearing of the threat) * near * the leg's side;
ahead-ness = cos(bearing of the threat) * near (the same for every leg; +1 = close and straight ahead, -1 = close and right behind).
Rule `legf` (38 parameters) = legg (28) + 5 for each threat number (phase rate 1, joint outputs 2, oscillation size 2), starting at zero.
Fitness = metres gained towards the target - PEN (30) if caught, mean over K (3) bearings.
Env: SEED, INIT (target_legg npz or empty), GENS (150), POP (64), LEGS (6), STEPS (400), K, VT (3.5), PEN, TAG.
Test (8 bearings x 20 seeds): gain, share caught, closest approach; the same with the threat sense off; without a threat;
with a faster threat (4.5 m/s); pure fleeing (no target signal: seconds survived against a 4.5 m/s threat); on 8 and 12 legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_target import LegGain, wrap, BEAR
E = os.environ.get
CATCH, NEAR = 1.5, 15.0
PEN = float(E('PEN', '30'))


class LegFlee(LegGain):
    def __init__(self, n_legs=None): super().__init__(); self.n = 38

    def init(self, rng): return np.concatenate([super().init(rng), np.zeros(10)])

    def reset(self, theta, rng, env): super().reset(theta, rng, env); q = theta[28:38].reshape(2, 5); self.Ft, self.Wt, self.Gt = q[:, 0], q[:, 1:3], q[:, 3:5]

    def act(self, leg, body, cmd=0.0, threat=(0.0, 0.0)):
        n = len(leg); c = cmd * self.side; t = np.stack([threat[0] * self.side, np.full(n, threat[1])], 1)          # (n, 2)
        f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp + t @ self.Ft)) + 2 * np.pi * coup) * crawl.DT
        osc = np.stack([np.cos(self.phi), np.sin(self.phi)], 1) @ self.W[:, :2].T * (1 + c[:, None] * self.G + t @ self.Gt)
        rest = np.concatenate([leg, c[:, None], np.ones((n, 1))], 1) @ self.W[:, 2:].T
        return np.tanh(osc + rest + t @ self.Wt)


def rollout(ctrl, theta, seed, bearing, n_legs=6, steps=400, D=40.0, vt=3.5, sense=True, target=True, threat=True, record=False):
    env = crawl.Crawler(n_legs); leg, body = env.reset(int(seed)); rng = np.random.default_rng(int(seed) + 1)
    ctrl.reset(theta, rng, env); T = D * np.array([np.cos(bearing), np.sin(bearing)]); r2 = np.random.default_rng(int(seed) + 3)
    a, d0 = r2.uniform(-np.pi, np.pi), r2.uniform(8, 14); X = d0 * np.array([np.cos(a), np.sin(a)]) if threat else np.array([1e6, 1e6])
    caught, closest, tr, t = False, 1e9, [], 0
    for t in range(steps):
        d = T - env.pos; cmd = float(np.clip(wrap(np.arctan2(d[1], d[0]) - env.th) / (np.pi / 2), -1, 1)) if target else 0.0
        e = X - env.pos; dist = float(np.hypot(*e)); b = np.arctan2(e[1], e[0]) - env.th; near = float(np.clip(1 - dist / NEAR, 0, 1))
        th_in = (np.sin(b) * near, np.cos(b) * near) if (sense and threat) else (0.0, 0.0)
        leg, body, info = env.step(ctrl.act(leg, body, cmd, th_in))
        if threat:
            e = env.pos - X; dist = float(np.hypot(*e)); X = X + e / max(dist, 1e-9) * min(vt * crawl.DT, dist); dist = float(np.hypot(*(env.pos - X))); closest = min(closest, dist)
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), ctrl.phi.copy(), X.copy()))
        if threat and dist < CATCH: caught = True; break
    gain = float(D - np.hypot(*(T - env.pos)))
    out = dict(gain=gain, caught=caught, closest=closest if threat else float('nan'), alive_s=(t + 1) * crawl.DT, fit=gain - PEN * caught)
    if record: out.update(trace=tr, env=env, target=T)
    return out


def test(theta, n_legs, steps, seeds=range(200_000, 200_020), **kw):
    ctrl = LegFlee(); r = [rollout(ctrl, theta, s * 10 + j, np.deg2rad(b), n_legs, steps, **kw) for j, b in enumerate(BEAR) for s in seeds]
    return dict(gain=float(np.mean([q['gain'] for q in r])), caught=float(np.mean([q['caught'] for q in r])), closest=float(np.mean([q['closest'] for q in r])),
                alive_s=float(np.mean([q['alive_s'] for q in r])), n=len(r))


def main():
    seed, init, gens, pop = int(E('SEED', '1')), E('INIT', ''), int(E('GENS', '150')), int(E('POP', '64'))
    L, steps, K, vt, tag, sigma, lr = int(E('LEGS', '6')), int(E('STEPS', '400')), int(E('K', '3')), float(E('VT', '3.5')), E('TAG', ''), 0.1, 0.05
    ctrl = LegFlee(); rng = np.random.default_rng(seed + 700); theta = ctrl.init(rng); n = ctrl.n
    if init: theta = np.concatenate([np.load(f'{HERE}/{init}', allow_pickle=True)['theta'][:28], np.zeros(10)])
    name = f"flee_legf_{L}_{seed}{'_ft' if init else ''}{tag}"
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(seed=seed, init=init, gens=gens, pop=pop, legs=L, steps=steps, K=K, vt=vt, pen=PEN, sigma=sigma, lr=lr, nparams=n, bellyscale=crawl.BSCALE); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    start = test(theta, L, steps, seeds=range(200_000, 200_005), vt=vt)
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, L, steps, seeds=range(100_000, 100_002), vt=vt); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  gain {s['gain']:6.2f} m  caught {s['caught']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        bs = np.random.default_rng(gseed + 5).uniform(-np.pi, np.pi) + 2 * np.pi * np.arange(K) / K
        F = np.array([np.mean([rollout(ctrl, th, gseed + j, b, L, steps, vt=vt)['fit'] for j, b in enumerate(bs)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind='legf', legs=L)
    s5 = range(200_000, 200_005)
    out = dict(start=start, threat=test(theta, L, steps, vt=vt), sense_off=test(theta, L, steps, vt=vt, sense=False), no_threat=test(theta, L, steps, threat=False),
               fast_threat=test(theta, L, steps, seeds=s5, vt=4.5), pure_flee=test(theta, L, 750, seeds=s5, vt=4.5, target=False),
               pure_flee_sense_off=test(theta, L, 750, seeds=s5, vt=4.5, target=False, sense=False),
               legs_8=test(theta, 8, steps, seeds=s5, vt=vt), legs_12=test(theta, 12, steps, seeds=s5, vt=vt))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} gain {q['gain']:.1f} m, caught {q['caught']:.0%}, alive {q['alive_s']:.1f} s" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
