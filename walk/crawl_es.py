"""Controllers + evolution strategies for the top-down crawler (crawl.py).  KIND=leg SEED=1 python crawl_es.py
Controllers (flat parameter vectors; reset(theta, rng, env), act(leg, body, cmd) -> (n, 2) actions):
  leg   ONE rule shared by every leg (26 parameters, whatever the number of legs). Each leg has one phase oscillator.
        It is coupled only to its neighbours: the opposite leg of its pair, the leg in front and the leg behind on its side
        (a strength and a phase offset for each of the three kinds of neighbour). Its own sensors (swing, lift, grip) and
        "belly on the ground" shift its phase rate. Its two joint velocities = tanh(linear map of (cos, sin of its phase, swing,
        lift, grip, command, 1)). Phases start at random, so the gait has to form through the coupling.
  leg2  leg + two neighbour senses (see LegRule). leg3  leg + link parameters that depend on the local body shape:
        a link that touches a leg with all three neighbours has its own strength and offset (6 more parameters, start at zero).
  sine  open loop, separate parameters per leg: joint velocity = tanh(a cos + b sin + c) of one shared learned frequency.
  mlp   all sensors of all legs -> 16 tanh units -> all joint velocities. Tied to one number of legs.
Env: KIND, SEED, GENS (300), POP (64), SIGMA (0.1), LR (0.05), WORKERS (2), LEGS (6), STEPS (500), TAG,
     MIXP (0.5, chance of the removed leg), MIX (0; 2 = leg rules only: every candidate runs on a 6-leg AND a 4-leg body each
     generation and its two ranks are averaged; 1 = leg rules only: every generation draws a body with 4, 6, 8 or 10 legs and, half the time, one leg removed).
Fitness of an episode: forward distance - 0.5 |sideways drift|. One rollout per perturbation, shared seed per generation.
After the search the final parameters are tested on 20 fresh seeds: intact, each single leg removed, and (leg rule only,
unchanged parameters) bodies with 4, 8, 10 and 12 legs. Outputs runs/crawl_<kind>_<legs>_<seed><tag>.npz, results/….json."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
E = os.environ.get


class LegRule:
    """nb = True (kind leg2, 32 parameters): each leg also senses its neighbours: the share of its existing neighbours that
    grip the ground, and how many neighbours it has (of 3). Both feed the phase rate and the joint outputs."""
    def __init__(self, n_legs=None, nb=False, adapt=False): self.nbs = nb; self.adapt = adapt; self.n = 32 if (nb or adapt) else 26

    def init(self, rng):
        th = np.concatenate([[0.0], rng.standard_normal(4) * 0.1, [0.0], rng.standard_normal(3) * 0.5, rng.uniform(-np.pi, np.pi, 3), rng.standard_normal(14) * 0.5])
        return np.concatenate([th, np.zeros(6)]) if (self.nbs or self.adapt) else th   # the extra weights start at zero

    def reset(self, theta, rng, env):
        n = env.n; i = np.arange(n); self.side = env.side; self.alive = env.alive.copy()
        self.w0 = 2 * np.pi * 1.5 * np.exp(theta[0]); self.Fp = theta[1:6]; self.cw = theta[6:9]; self.cpsi = theta[9:12]; self.W = theta[12:26].reshape(2, 7)
        nb = np.stack([i ^ 1, i - 2, i + 2], 1); ok = (nb >= 0) & (nb < n); nb = np.where(ok, nb, 0)
        self.nb, self.ok = nb, ok & self.alive[nb]                       # a missing leg sends no signal
        self.phi = rng.uniform(0, 2 * np.pi, n)
        if self.nbs: self.Fp = np.concatenate([self.Fp, theta[26:28]]); self.W = np.concatenate([self.W, theta[28:32].reshape(2, 2)], 1)
        if self.adapt:      # kind leg3: a link that touches a leg with all 3 neighbours gets its own strength and phase offset
            mid = self.ok.sum(1) == 3; m = (mid[:, None] | mid[self.nb]).astype(float)
            self.cw = self.cw + theta[26:29] * m; self.cpsi = self.cpsi + theta[29:32] * m

    def act(self, leg, body, cmd=0.0):
        n = len(leg); c = cmd * self.side
        f = np.concatenate([leg, np.full((n, 1), body[3]), c[:, None]], 1)
        if self.nbs:
            cnt = self.ok.sum(1); e = np.stack([(self.ok * leg[:, 2][self.nb]).sum(1) / np.maximum(cnt, 1), cnt / 3], 1); f = np.concatenate([f, e], 1)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp)) + 2 * np.pi * coup) * crawl.DT
        x = np.concatenate([np.cos(self.phi)[:, None], np.sin(self.phi)[:, None], leg, c[:, None], np.ones((n, 1))], 1)
        if self.nbs: x = np.concatenate([x, e], 1)
        return np.tanh(x @ self.W.T)


class Sine:
    def __init__(self, n_legs): self.nl = n_legs; self.n = 1 + 6 * n_legs

    def init(self, rng): return np.concatenate([[0.0], rng.standard_normal(6 * self.nl) * 0.5])

    def reset(self, theta, rng, env): self.f = 1.5 * np.exp(theta[0]); self.P = theta[1:].reshape(self.nl, 2, 3); self.ph = 0.0

    def act(self, leg, body, cmd=0.0):
        self.ph += 2 * np.pi * self.f * crawl.DT
        return np.tanh(self.P @ np.array([np.cos(self.ph), np.sin(self.ph), 1.0]))


class MLP:
    def __init__(self, n_legs, hidden=16):
        self.nl, self.h, self.ni = n_legs, hidden, 3 * n_legs + 4; self.n = hidden * self.ni + hidden + 2 * n_legs * hidden + 2 * n_legs

    def init(self, rng):
        return np.concatenate([rng.standard_normal(self.h * self.ni) / np.sqrt(self.ni), np.zeros(self.h), rng.standard_normal(2 * self.nl * self.h) * 0.5 / np.sqrt(self.h), np.zeros(2 * self.nl)])

    def reset(self, theta, rng, env):
        h, ni, no = self.h, self.ni, 2 * self.nl; i = h * ni
        self.W1 = theta[:i].reshape(h, ni); self.b1 = theta[i:i + h]; self.W2 = theta[i + h:i + h + no * h].reshape(no, h); self.b2 = theta[i + h + no * h:]

    def act(self, leg, body, cmd=0.0):
        return np.tanh(self.W2 @ np.tanh(self.W1 @ np.concatenate([leg.ravel(), body]) + self.b1) + self.b2).reshape(self.nl, 2)


def make(kind, n_legs): return LegRule(n_legs, nb=True) if kind == 'leg2' else LegRule(n_legs, adapt=True) if kind == 'leg3' else dict(leg=LegRule, sine=Sine, mlp=MLP)[kind](n_legs)


def rollout(ctrl, theta, seed, n_legs=6, steps=500, dead=(), cmd=0.0, record=False):
    env = crawl.Crawler(n_legs); env.alive[list(dead)] = False; leg, body = env.reset(int(seed)); rng = np.random.default_rng(int(seed) + 1)
    ctrl.reset(theta, rng, env); bel, tr = 0, []
    for t in range(steps):
        leg, body, info = env.step(ctrl.act(leg, body, cmd)); bel += info['belly']
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), getattr(ctrl, 'phi', np.zeros(env.n)).copy()))
    out = dict(x=float(info['x']), y=float(info['y']), heading=float(info['heading']), belly=bel / steps, fit=float(info['x'] - 0.5 * abs(info['y'])))
    if record: out['trace'] = tr; out['env'] = env
    return out


_c = {}


def _work(args):
    kind, n_legs, thetas, seed, steps, dead = args
    if (kind, n_legs) not in _c: _c[kind, n_legs] = make(kind, n_legs)
    return [rollout(_c[kind, n_legs], th, seed, n_legs, steps, dead) for th in thetas]


def score(pool, kind, n_legs, theta, steps, dead=(), seeds=range(200_000, 200_020)):
    r = [x[0] for x in pool.map(_work, [(kind, n_legs, [theta], s, steps, dead) for s in seeds])]
    return dict(x=float(np.mean([q['x'] for q in r])), x_min=float(np.min([q['x'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])),
                turn=float(np.mean([abs(q['heading']) for q in r])), belly=float(np.mean([q['belly'] for q in r])), n=len(r))


def main():
    import multiprocessing as mp
    kind, seed, gens, pop = E('KIND', 'leg'), int(E('SEED', '0')), int(E('GENS', '300')), int(E('POP', '64'))
    sigma, lr, workers, L, steps, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('WORKERS', '2')), int(E('LEGS', '6')), int(E('STEPS', '500')), E('TAG', '')
    mix = int(E('MIX', '0')) if kind.startswith('leg') else 0; mixp = float(E('MIXP', '0.5')); tag = (('_mb' if mix == 2 else '_mix') if mix else '') + tag
    ctrl = make(kind, L); rng = np.random.default_rng(seed); theta = ctrl.init(rng); n = ctrl.n
    name = f'crawl_{kind}_{L}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(kind=kind, seed=seed, gens=gens, pop=pop, sigma=sigma, lr=lr, legs=L, steps=steps, nparams=n, mix=int(mix)); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    with mp.Pool(workers) as pool:
        for gen in range(gens):
            if gen % 20 == 0:
                s = score(pool, kind, L, theta, steps, seeds=range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
                print(f"gen {gen:4d}  forward {s['x']:6.2f} m  sideways {s['absy']:5.2f}  belly down {s['belly']:4.0%}  {time.time() - t0:4.0f}s", flush=True)
            eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen
            Lg, dead = L, ()
            if mix == 1:
                rg = np.random.default_rng(gseed + 5); Lg = int(rg.choice([4, 6, 8, 10])); dead = (int(rg.integers(Lg)),) if rg.random() < mixp else ()
            res = pool.map(_work, [(kind, Lg, cand[ix], gseed, steps, dead) for ix in np.array_split(np.arange(pop), workers)])
            F = np.array([r['fit'] for ch in res for r in ch]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            if mix == 2:      # every candidate is also run on a 4-leg body (res above is the 6-leg body); the two centred ranks are averaged
                res4 = pool.map(_work, [(kind, 4, cand[ix], gseed, steps, ()) for ix in np.array_split(np.arange(pop), workers)])
                F4 = np.array([r['fit'] for ch in res4 for r in ch]); r4 = np.empty(pop); r4[np.argsort(F4)] = np.arange(pop); rk = (rk + r4 / (pop - 1) - 0.5) / 2
            g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
            theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
        test = dict(intact=score(pool, kind, L, theta, steps))
        lost = [score(pool, kind, L, theta, steps, dead=(j,)) for j in range(L)]
        test['one_leg_removed'] = dict(x=float(np.mean([q['x'] for q in lost])), x_each=[q['x'] for q in lost], absy=float(np.mean([q['absy'] for q in lost])), turn=float(np.mean([q['turn'] for q in lost])))
        if kind.startswith('leg'):
            for L2 in (4, 8, 10, 12, 14): test[f'{L2}_legs'] = score(pool, kind, L2, theta, steps)
            for L2 in (4, 6, 8, 12):
                q = [score(pool, kind, L2, theta, steps, dead=(j,), seeds=range(200_000, 200_005)) for j in range(L2)]
                if L2 > 4:
                    rg = np.random.default_rng(L2); prs = [tuple(int(a) for a in rg.choice(L2, 2, replace=False)) for _ in range(10)]
                    q2 = [score(pool, kind, L2, theta, steps, dead=d, seeds=range(200_000, 200_005)) for d in prs]
                    test[f'{L2}_legs_two_removed'] = dict(x=float(np.mean([a['x'] for a in q2])), absy=float(np.mean([a['absy'] for a in q2])))
                test[f'{L2}_legs_one_removed'] = dict(x=float(np.mean([a['x'] for a in q])), absy=float(np.mean([a['absy'] for a in q])), x_each=[a['x'] for a in q])
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, legs=L)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {v['x']:.1f} m (sideways {v['absy']:.1f})" for k, v in test.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
