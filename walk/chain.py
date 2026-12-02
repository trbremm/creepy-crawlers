"""Legless segmented bodies seen from above (snake, worm), a shared per-segment rule, and its training.
  KIND=seg BODY=snake SEED=1 python chain.py

Body: a chain of N links, head first. Joint i (between link i-1 and link i) can bend; each link can stretch.
Like crawl.py the physics is friction dominated: each step the controller changes the shape, and the whole body takes the
rigid motion (2 translations + rotation) for which the ground friction forces and torque sum to zero. Friction on a link is
proportional to its sliding speed, with different coefficients along (CT) and across (CN) the link, and is multiplied by
(rest length / length) ** ANCHOR, so a contracted (fat) link grips harder.
  snake: bends only; sliding sideways is 10x harder than lengthwise (CN = 10 CT). Moves by lateral undulation, if at all.
  worm:  stretches only; contracted links grip (ANCHOR = 6). Moves by waves of contraction (peristalsis), if at all.
  eel:   both.
Action per link, 2 numbers in [-1, 1]: bend rate of the joint in front of it, stretch rate. A body ignores what it cannot do.
Sensors per link (local): bend of the joint in front, bend of the joint behind, own stretch.

Controllers: seg (20 parameters for any length and any body): one phase oscillator per link, coupled to the link in front and
the link behind (a strength and a phase offset each); own sensors shift its phase rate; its two action values =
tanh(linear map of (cos, sin of its phase, sensors, 1)). Phases start at random.
             sine (6N + 1): open loop, separate parameters per link; tied to one length.
Env: KIND (seg | sine), BODY (snake | worm | eel | mix = snake or worm drawn each generation), N (12), SEED, GENS (200), POP (64),
     SIGMA (0.1), LR (0.05), WORKERS (2), STEPS (300), TAG, FITM.  Fitness: forward travel - 0.5 |sideways|, in body lengths; forward travel =
     the least of centre, head and tail (FITM=min), so that curling up scores nothing; FITM=centre is the first runs' measure.
After training: 20 fresh seeds on snake and worm bodies of 6, 8, 12, 16 and 24 links (seg only), and the travelling wave
(phase lag per link, wavelength in links, lock) measured from the bend (snake) or stretch (worm) of each link."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
E = os.environ.get
DT, L0, BMAX, SMAX, VB, VS = 0.02, 0.5, 0.9, 0.4, 5.0, 3.0
FITM = E('FITM', 'min')     # min (default since 19:15 on 2026-12-01) | centre (the first runs)
BODIES = dict(snake=dict(bend=True, stretch=False, ct=1.0, cn=10.0, anchor=0.0), worm=dict(bend=False, stretch=True, ct=1.0, cn=3.0, anchor=6.0),
              eel=dict(bend=True, stretch=True, ct=1.0, cn=10.0, anchor=6.0))


class Chain:
    def __init__(self, n=12, body='snake'):
        self.n = n; self.body = body; self.__dict__.update(BODIES[body]); self.reset()

    def reset(self, seed=None):
        rng = np.random.default_rng(seed); self.pos = np.zeros(2); self.th = 0.0; self.t = 0
        self.b = rng.uniform(-0.05, 0.05, self.n) * self.bend if seed is not None else np.zeros(self.n); self.b[0] = 0.0     # b[i] = joint in front of link i
        self.s = np.zeros(self.n)                                                                                            # stretch: length = L0 (1 + s)
        self.x0 = self.centre(); self.w0 = self.world(); return self.obs()

    def shape(self, b=None, s=None):
        """Nodes (n+1, 2), link midpoints (n, 2) and link directions (n,) in the frame of link 0 (head at the origin, facing +x)."""
        b = self.b if b is None else b; s = self.s if s is None else s
        al = np.cumsum(b); d = (L0 * (1 + s))[:, None] * np.stack([np.cos(al), np.sin(al)], 1)
        nodes = np.concatenate([np.zeros((1, 2)), -np.cumsum(d, 0)]); return nodes, (nodes[:-1] + nodes[1:]) / 2, al

    def world(self):
        nodes = self.shape()[0]; c, s = np.cos(self.th), np.sin(self.th); return self.pos + nodes @ np.array([[c, s], [-s, c]])

    def centre(self):
        return self.world().mean(0)

    def obs(self):
        return np.stack([self.b / BMAX, np.append(self.b[1:], 0.0) / BMAX, self.s / SMAX], 1)

    def step(self, action):
        a = np.clip(np.asarray(action, float).reshape(self.n, 2), -1, 1)
        b2 = np.clip(self.b + VB * a[:, 0] * DT, -BMAX, BMAX) * self.bend; b2[0] = 0.0
        s2 = np.clip(self.s + VS * a[:, 1] * DT, -SMAX, SMAX) * self.stretch
        _, m0, al = self.shape(); _, m1, _ = self.shape(b2, s2); u = (m1 - m0) / DT; ln = L0 * (1 + self.s)
        k = ln * (1 / (1 + self.s)) ** self.anchor; t = np.stack([np.cos(al), np.sin(al)], 1); nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        K = k[:, None, None] * (self.ct * t[:, :, None] * t[:, None, :] + self.cn * nrm[:, :, None] * nrm[:, None, :])     # (n, 2, 2)
        B = np.zeros((self.n, 2, 3)); B[:, 0, 0] = B[:, 1, 1] = 1; B[:, 0, 2] = -m0[:, 1]; B[:, 1, 2] = m0[:, 0]
        A = np.einsum('nij,njk,nkl->il', B.transpose(0, 2, 1), K, B); rhs = -np.einsum('nij,njk,nk->i', B.transpose(0, 2, 1), K, u)
        v = np.linalg.solve(A + 1e-9 * np.eye(3), rhs); c, s = np.cos(self.th), np.sin(self.th)
        self.pos = self.pos + DT * np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]]); self.th += DT * v[2]; self.b, self.s = b2, s2; self.t += 1
        return self.obs()


class SegRule:
    n = 20

    def __init__(self, n_links=None): pass

    def init(self, rng):
        return np.concatenate([[0.0], rng.standard_normal(3) * 0.1, rng.standard_normal(2) * 0.5, rng.uniform(-np.pi, np.pi, 2), rng.standard_normal(12) * 0.5])

    def reset(self, theta, rng, env):
        n = env.n; i = np.arange(n); self.w0 = 2 * np.pi * 1.0 * np.exp(theta[0]); self.Fp = theta[1:4]; self.cw = theta[4:6]; self.cpsi = theta[6:8]
        self.W = theta[8:20].reshape(2, 6); nb = np.stack([i - 1, i + 1], 1); self.ok = (nb >= 0) & (nb < n); self.nb = np.where(self.ok, nb, 0)
        self.phi = rng.uniform(0, 2 * np.pi, n)

    def act(self, o):
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(o @ self.Fp)) + 2 * np.pi * coup) * DT
        x = np.concatenate([np.cos(self.phi)[:, None], np.sin(self.phi)[:, None], o, np.ones((len(o), 1))], 1)
        return np.tanh(x @ self.W.T)


class Sine:
    def __init__(self, n_links): self.nl = n_links; self.n = 1 + 6 * n_links

    def init(self, rng): return np.concatenate([[0.0], rng.standard_normal(6 * self.nl) * 0.5])

    def reset(self, theta, rng, env): self.f = np.exp(theta[0]); self.P = theta[1:].reshape(self.nl, 2, 3); self.ph = 0.0

    def act(self, o):
        self.ph += 2 * np.pi * self.f * DT; return np.tanh(self.P @ np.array([np.cos(self.ph), np.sin(self.ph), 1.0]))


def make(kind, n): return SegRule(n) if kind == 'seg' else Sine(n)


def rollout(ctrl, theta, seed, n=12, body='snake', steps=300, record=False):
    env = Chain(n, body); o = env.reset(int(seed)); ctrl.reset(theta, np.random.default_rng(int(seed) + 1), env); tr = []
    for _ in range(steps):
        o = env.step(ctrl.act(o))
        if record: tr.append((env.world().copy(), env.b.copy(), env.s.copy(), getattr(ctrl, 'phi', np.zeros(n)).copy()))
    d = (env.centre() - env.x0) / (n * L0)                                # in body lengths
    w = env.world(); he, ta = (w[0, 0] - env.w0[0, 0]) / (n * L0), (w[-1, 0] - env.w0[-1, 0]) / (n * L0); xm = float(min(d[0], he, ta))
    # xmin: the least of the forward travel of the centre, the head and the tail. Curling up moves the centre and one end but not all three.
    out = dict(x=float(d[0]), y=float(d[1]), xmin=xm, fit=float((xm if FITM == 'min' else d[0]) - 0.5 * abs(d[1])))
    if record: out['trace'] = tr
    return out


def wave(kind, theta, n, body, seeds=range(400_000, 400_005), steps=500):
    """Travelling wave along the body: phase lag per link (share of a cycle, signed: > 0 = wave runs head to tail),
    wavelength in links, lock (1 = the same lag between every pair of neighbours), frequency."""
    z, hz = [], []
    for sd in seeds:
        r = rollout(make(kind, n), theta, sd, n, body, steps, record=True); k = 1 if body == 'snake' else 2
        G = np.array([t[k] for t in r['trace']])[steps // 3:]; G = G[:, 1:] if body == 'snake' else G
        F = np.fft.rfft(G - G.mean(0), axis=0); P = (np.abs(F) ** 2).sum(1); P[0] = 0; j = int(P.argmax()); hz.append(j / (len(G) * DT))
        if P[j] > 1e-9: z += list(np.exp(1j * (np.angle(F[j, :-1]) - np.angle(F[j, 1:]))))
    if not z: return dict(lag=float('nan'), wavelength=float('nan'), lock=float('nan'), hz=float(np.mean(hz)))
    lag = float(np.angle(np.mean(z)) / (2 * np.pi)); return dict(lag=lag, wavelength=float(1 / abs(lag)) if abs(lag) > 1e-3 else float('inf'), lock=float(abs(np.mean(z))), hz=float(np.mean(hz)))


_c = {}


def _work(args):
    kind, n, body, thetas, seed, steps = args
    if (kind, n) not in _c: _c[kind, n] = make(kind, n)
    return [rollout(_c[kind, n], th, seed, n, body, steps) for th in thetas]


def score(pool, kind, n, body, theta, steps, seeds=range(200_000, 200_020)):
    r = [x[0] for x in pool.map(_work, [(kind, n, body, [theta], s, steps) for s in seeds])]
    return dict(x=float(np.mean([q['x'] for q in r])), xmin=float(np.mean([q['xmin'] for q in r])), x_min=float(np.min([q['x'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])))


def main():
    import multiprocessing as mp
    kind, body, n, seed, gens, pop = E('KIND', 'seg'), E('BODY', 'snake'), int(E('N', '12')), int(E('SEED', '0')), int(E('GENS', '200')), int(E('POP', '64'))
    sigma, lr, workers, steps, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('WORKERS', '2')), int(E('STEPS', '300')), E('TAG', '')
    ctrl = make(kind, n); rng = np.random.default_rng(seed); theta = ctrl.init(rng); P = ctrl.n
    name = f'chain_{kind}_{body}_{n}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(kind=kind, body=body, n=n, seed=seed, gens=gens, pop=pop, sigma=sigma, lr=lr, steps=steps, nparams=P, fitm=FITM); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(P), np.zeros(P), 0.9, 0.999, [], time.time(); tb = ['snake', 'worm'] if body == 'mix' else [body]
    with mp.Pool(workers) as pool:
        for gen in range(gens):
            if gen % 20 == 0:
                s = {b: score(pool, kind, n, b, theta, steps, seeds=range(100_000, 100_005))['x'] for b in tb}; hist.append(dict(gen=gen, **s))
                print(f"gen {gen:4d}  " + '  '.join(f'{b} {x:6.2f} body lengths' for b, x in s.items()) + f'  {time.time() - t0:4.0f}s', flush=True)
            eps = rng.standard_normal((pop // 2, P)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen
            bg = tb[gen % len(tb)]
            res = pool.map(_work, [(kind, n, bg, cand[ix], gseed, steps) for ix in np.array_split(np.arange(pop), workers)])
            F = np.array([r['fit'] for ch in res for r in ch]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
            theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
        test = {}
        for b in ('snake', 'worm'):
            for n2 in ((6, 8, 12, 16, 24) if kind == 'seg' else (n,)):
                test[f'{b}_{n2}'] = dict(**score(pool, kind, n2, b, theta, steps), **wave(kind, theta, n2, b))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, n=n, body=body)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['x']:.2f} (lag {q['lag']:.3f}, lock {q['lock']:.2f})" for k, q in test.items()) + f'; {time.time() - t0:.0f}s', flush=True)


def hand(body, n=12, lag=0.1, freq=1.0, amp=0.6, steps=300):
    """Open-loop travelling wave for checking the simulator: link i follows amp * sin(2 pi (freq t + lag i))."""
    env = Chain(n, body); env.reset(); i = np.arange(n)
    for t in range(steps):
        tgt = amp * np.sin(2 * np.pi * (freq * t * DT + lag * i)); a = np.stack([(tgt * BMAX - env.b) / (VB * DT), (tgt * SMAX - env.s) / (VS * DT)], 1); env.step(a)
    d = (env.centre() - env.x0) / (n * L0); return d[0], d[1]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        for body in ('snake', 'worm', 'eel'):
            for lag in (-0.2, -0.1, 0.0, 0.1, 0.2):
                x, y = hand(body, lag=lag); print(f'{body:5s} wave lag {lag:+.1f} cycles per link: forward {x:6.2f} body lengths, sideways {y:5.2f}')
    else:
        main()
