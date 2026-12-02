"""Target sense for the crawler (roadmap step 1, LOG 2026-12-01).  KIND=leg SEED=1 python crawl_target.py
A target sits far away (D metres) at some bearing. Every step each leg gets ONE number through the command input the leg rule
already had: cmd = bearing of the target relative to the body's heading, clip(bearing / 90 degrees, -1, 1), and the rule
multiplies it by the leg's side (+1 left, -1 right). So a left and a right leg get opposite signs; nothing else tells them apart.
Kinds:
  leg    the unchanged 26-parameter shared leg rule (crawl_es.LegRule); the command adds to the phase rate and to the joint outputs.
  legg   leg + 2 parameters: the command also scales the size of the leg's swing and lift oscillation (gain 1 + G * cmd * side).
  mlp    all sensors of all legs + the command -> 16 tanh units -> all joints (588 parameters for 6 legs). Not shared, one body only.
Fitness of a candidate = mean over K bearings (evenly spaced round the circle, random rotation per generation, shared by all
candidates) of the distance gained towards the target. A controller that cannot steer scores about 0 on average.
Env: KIND, SEED, GENS (200), POP (64), SIGMA (0.1), LR (0.05), LEGS (6), STEPS (300), K (3), D (40), TAG.
Final test (20 seeds per bearing): bearings 0, +-45, +-90, +-135, 180 degrees; leg rules also on 4, 8 and 12 legs.
Outputs runs/target_<kind>_<legs>_<seed><tag>.npz, results/target_....json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from crawl_es import LegRule
E = os.environ.get
BEAR = (0, 45, -45, 90, -90, 135, -135, 180)


class LegGain(LegRule):
    def __init__(self, n_legs=None): super().__init__(); self.n = 28

    def init(self, rng): return np.concatenate([super().init(rng), np.zeros(2)])

    def reset(self, theta, rng, env): super().reset(theta, rng, env); self.G = theta[26:28]

    def act(self, leg, body, cmd=0.0):
        n = len(leg); c = cmd * self.side; f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp)) + 2 * np.pi * coup) * crawl.DT
        osc = np.stack([np.cos(self.phi), np.sin(self.phi)], 1) @ self.W[:, :2].T * (1 + c[:, None] * self.G)
        rest = np.concatenate([leg, c[:, None], np.ones((n, 1))], 1) @ self.W[:, 2:].T
        return np.tanh(osc + rest)


class MLPc:
    def __init__(self, n_legs, hidden=16):
        self.nl, self.h, self.ni = n_legs, hidden, 3 * n_legs + 5; self.n = hidden * self.ni + hidden + 2 * n_legs * hidden + 2 * n_legs

    def init(self, rng):
        return np.concatenate([rng.standard_normal(self.h * self.ni) / np.sqrt(self.ni), np.zeros(self.h), rng.standard_normal(2 * self.nl * self.h) * 0.5 / np.sqrt(self.h), np.zeros(2 * self.nl)])

    def reset(self, theta, rng, env):
        h, ni, no = self.h, self.ni, 2 * self.nl; i = h * ni
        self.W1 = theta[:i].reshape(h, ni); self.b1 = theta[i:i + h]; self.W2 = theta[i + h:i + h + no * h].reshape(no, h); self.b2 = theta[i + h + no * h:]

    def act(self, leg, body, cmd=0.0):
        return np.tanh(self.W2 @ np.tanh(self.W1 @ np.concatenate([leg.ravel(), body, [cmd]]) + self.b1) + self.b2).reshape(self.nl, 2)


def make(kind, n_legs): return dict(leg=LegRule, legg=LegGain, mlp=MLPc)[kind](n_legs)


def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi


def rollout(ctrl, theta, seed, bearing, n_legs=6, steps=300, D=40.0, dead=(), record=False, sense=True):
    """bearing in radians (0 = straight ahead, positive = to the left). Returns gain = metres closer to the target."""
    env = crawl.Crawler(n_legs); env.alive[list(dead)] = False; leg, body = env.reset(int(seed)); rng = np.random.default_rng(int(seed) + 1)
    ctrl.reset(theta, rng, env); T = D * np.array([np.cos(bearing), np.sin(bearing)]); bel, tr = 0, []
    for t in range(steps):
        d = T - env.pos; b = wrap(np.arctan2(d[1], d[0]) - env.th); cmd = float(np.clip(b / (np.pi / 2), -1, 1)) if sense else 0.0
        leg, body, info = env.step(ctrl.act(leg, body, cmd)); bel += info['belly']
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), getattr(ctrl, 'phi', np.zeros(env.n)).copy(), cmd))
    d = T - env.pos; out = dict(gain=float(D - np.hypot(*d)), err=float(abs(wrap(np.arctan2(d[1], d[0]) - env.th))), belly=bel / steps)
    if record: out['trace'] = tr; out['env'] = env; out['target'] = T
    return out


_c = {}


def _work(args):
    kind, n_legs, thetas, seed, bearings, steps, D, dead = args
    if (kind, n_legs) not in _c: _c[kind, n_legs] = make(kind, n_legs)
    return [[rollout(_c[kind, n_legs], th, seed + j, b, n_legs, steps, D, dead) for j, b in enumerate(bearings)] for th in thetas]


def test(kind, n_legs, theta, steps, D, dead=(), seeds=range(200_000, 200_020)):
    """Per bearing: mean gain in metres and mean final bearing error in degrees."""
    ctrl = make(kind, n_legs); out = {}
    for bd in BEAR:
        r = [rollout(ctrl, theta, s, np.deg2rad(bd), n_legs, steps, D, dead) for s in seeds]
        out[str(bd)] = dict(gain=float(np.mean([q['gain'] for q in r])), gain_min=float(np.min([q['gain'] for q in r])), err_deg=float(np.rad2deg(np.mean([q['err'] for q in r]))), n=len(r))
    out['mean_gain'] = float(np.mean([out[str(b)]['gain'] for b in BEAR])); return out


def main():
    kind, seed, gens, pop = E('KIND', 'leg'), int(E('SEED', '0')), int(E('GENS', '200')), int(E('POP', '64'))
    sigma, lr, L, steps, K, D, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('LEGS', '6')), int(E('STEPS', '300')), int(E('K', '3')), float(E('D', '40')), E('TAG', '')
    ctrl = make(kind, L); rng = np.random.default_rng(seed); theta = ctrl.init(rng); n = ctrl.n
    if E('INIT', ''): theta = np.load(f"{HERE}/{E('INIT')}", allow_pickle=True)['theta'].copy()     # fine-tune from a trained rule (e.g. with SELFCOL=1)
    name = f'target_{kind}_{L}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(init=E('INIT', ''), selfcol=crawl.SELFCOL, kind=kind, seed=seed, gens=gens, pop=pop, sigma=sigma, lr=lr, legs=L, steps=steps, K=K, D=D, nparams=n); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens):
        if gen % 20 == 0:
            r = [rollout(ctrl, theta, 100_000 + j, np.deg2rad(bd), L, steps, D) for j, bd in enumerate(BEAR)]
            hist.append(dict(gen=gen, gain=float(np.mean([q['gain'] for q in r])), front=r[0]['gain'], back=r[-1]['gain']))
            print(f"gen {gen:4d}  gain towards target: mean of 8 bearings {hist[-1]['gain']:6.2f} m  ahead {r[0]['gain']:6.2f}  behind {r[-1]['gain']:6.2f}  {time.time() - t0:5.0f}s", flush=True)
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        bs = np.random.default_rng(gseed + 5).uniform(-np.pi, np.pi) + 2 * np.pi * np.arange(K) / K
        res = _work((kind, L, cand, gseed, bs, steps, D, ()))
        F = np.array([np.mean([q['gain'] for q in r]) for r in res]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, legs=L)
    out = {f'{L}_legs': test(kind, L, theta, steps, D)}
    ctrl0 = make(kind, L); r0 = [rollout(ctrl0, theta, s, np.deg2rad(bd), L, steps, D, sense=False) for bd in BEAR for s in range(200_000, 200_005)]
    out['sense_off_mean_gain'] = float(np.mean([q['gain'] for q in r0]))                     # control: the same rule with the target sense set to 0
    if kind.startswith('leg'):
        for L2 in (4, 8, 12): out[f'{L2}_legs'] = test(kind, L2, theta, steps, D, seeds=range(200_000, 200_005))
        out['6_legs_one_removed'] = float(np.mean([test(kind, 6, theta, steps, D, dead=(j,), seeds=range(200_000, 200_003))['mean_gain'] for j in range(6)]))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = out[f'{L}_legs']; print(f'--- {name}: gain per bearing (m): ' + ', '.join(f"{b}: {t[str(b)]['gain']:.1f}" for b in BEAR) + f"; mean {t['mean_gain']:.1f}; sense off {out['sense_off_mean_gain']:.1f}; "
                                + '; '.join(f"{k} {v['mean_gain'] if isinstance(v, dict) else v:.1f}" for k, v in out.items() if k not in (f'{L}_legs', 'sense_off_mean_gain')) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
