"""Snakes and snails (worm.py) driven by a volume of identical segment cells.   MODE=snake SEED=1 python worm_es.py
The controller is the same idea as milli_es.SegVolume without legs: a 1-D volume along the body, one cell per segment,
all cells with the same 38 weights, each wired only to the cell in front and the cell behind.
  cell  one phase oscillator, coupled to the cells in front and behind (a strength and a phase offset each). Its own
        sensors (bend, stretch, grip, own velocity along and across itself) and the command shift its rate. Outputs
        (bend velocity of the joint behind it, stretch velocity, grip velocity) = tanh(linear map of cos, sin of its phase,
        its sensors, command, 1). The snake uses only the bend output; the snail uses all three. Phases start at random.
  cellt the same cell, but its outputs are targets (bend angle, stretch, grip in [-1, 1] of their range) that the joint
        tracks at full speed, instead of velocities (38 weights). Velocity outputs let the bends drift to the limits
        and the snake curl up.
  sine  control: open loop, separate parameters per segment, out = tanh(a cos + b sin + c) at one learned frequency.
        Tied to one body length.
Env: MODE (snake|snail), KIND (cell|cellt|sine), INIT (unset | serp: start from a designed bending wave), SEED, NSEG (12), GENS (100), POP (64), SIGMA (0.1), LR (0.05), WORKERS (4),
     STEPS (300), TAG. Fitness: forward distance of the centroid - 0.5 |sideways|. Same ES as crawl_es / milli_es.
Test (cell only for other lengths): 20 fresh seeds at 6, 12, 20 and 32 segments; gait (phase lag per segment, wave length,
coherence); untrained steering probe (command +-1). -> runs/worm_<mode>_<kind>_<seed><tag>.npz, results/....json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import worm
from crawl import DT
E = os.environ.get


class Cell:
    n = 38

    def __init__(self, ns=None, target=False): self.target = target

    def init(self, rng):
        return np.concatenate([[0.0], rng.standard_normal(6) * 0.1, rng.standard_normal(2) * 0.5, rng.uniform(-np.pi, np.pi, 2), rng.standard_normal(27) * 0.5])

    def init_serp(self, rng, lag=2 * np.pi / 8, amp=1.2):
        """A designed starting point (INIT=serp): a head-to-tail bending wave, lag rad per segment, 1 Hz, bend target
        amp * sin(phase) through tanh; all other weights small and random. For cellt (target outputs)."""
        th = np.concatenate([[0.0], rng.standard_normal(6) * 0.01, [1.0, 1.0], [lag, -lag], rng.standard_normal(27) * 0.05])
        th[11 + 1] = amp; return th

    def reset(self, theta, rng, env):
        ns = env.ns; self.w0 = 2 * np.pi * 1.0 * np.exp(theta[0]); self.Fp = theta[1:7]; self.cw = theta[7:9]; self.cpsi = theta[9:11]
        self.W = theta[11:38].reshape(3, 9); k = np.arange(ns); nb = np.stack([k - 1, k + 1], 1); self.ok = (nb >= 0) & (nb < ns); self.nb = np.where(self.ok, nb, 0)
        self.phi = rng.uniform(0, 2 * np.pi, ns)

    def act(self, seg, cmd=0.0):
        ns = len(seg); c = np.full((ns, 1), cmd)
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(np.concatenate([seg, c], 1) @ self.Fp)) + 2 * np.pi * coup) * DT
        x = np.concatenate([np.cos(self.phi)[:, None], np.sin(self.phi)[:, None], seg, c, np.ones((ns, 1))], 1)
        out = np.tanh(x @ self.W.T)
        if not self.target: return out
        cur = np.stack([seg[:, 0], seg[:, 1], seg[:, 2] * 2 - 1], 1)                       # bend, stretch, grip mapped to [-1, 1]
        return np.clip(4.0 * (out - cur), -1, 1)


class Sine:
    def __init__(self, ns): self.ns = ns; self.n = 1 + 9 * ns

    def init(self, rng): return np.concatenate([[0.0], rng.standard_normal(9 * self.ns) * 0.5])

    def reset(self, theta, rng, env): self.f = 1.0 * np.exp(theta[0]); self.P = theta[1:].reshape(self.ns, 3, 3); self.ph = 0.0

    def act(self, seg, cmd=0.0):
        self.ph += 2 * np.pi * self.f * DT
        return np.tanh(self.P @ np.array([np.cos(self.ph), np.sin(self.ph), 1.0]))


def make(kind, ns): return Cell(ns, target=True) if kind == 'cellt' else dict(cell=Cell, sine=Sine)[kind](ns)


def rollout(kind, theta, seed, mode, ns=12, steps=300, cmd=0.0, record=False, stats=False):
    env = worm.Worm(ns, mode); seg, body = env.reset(int(seed)); ctrl = make(kind, ns); ctrl.reset(theta, np.random.default_rng(int(seed) + 1), env)
    tr, ph = [], []
    for t in range(steps):
        seg, body, info = env.step(ctrl.act(seg, cmd))
        if stats and t >= steps // 2 and kind.startswith('cell'): ph.append(ctrl.phi.copy())
        if record: tr.append((env.pos.copy(), env.th, env.shape()[0].copy(), env.shape()[1].copy(), env.g.copy(), env.e.copy(), getattr(ctrl, 'phi', np.zeros(ns)).copy()))
    out = dict(x=float(info['x']), y=float(info['y']), heading=float(info['heading']), fit=float(info['x'] - 0.5 * abs(info['y'])))
    if stats and kind.startswith('cell'):
        ph = np.array(ph); d = np.exp(1j * (ph[:, 1:] - ph[:, :-1])); lag = np.angle(d.mean())          # rear minus front
        out.update(lag=float(lag), coherence=float(np.abs(np.mean(d * np.exp(-1j * lag)))))
    if record: out['trace'] = tr; out['env'] = env
    return out


def _work(args):
    kind, thetas, seed, mode, ns, steps, cmd, stats = args
    return [rollout(kind, th, seed, mode, ns, steps, cmd, stats=stats) for th in thetas]


def score(pool, kind, theta, mode, ns, steps, cmd=0.0, seeds=range(200_000, 200_020), stats=False):
    r = [x[0] for x in pool.map(_work, [(kind, [theta], s, mode, ns, steps, cmd, stats) for s in seeds])]
    out = dict(x=float(np.mean([q['x'] for q in r])), x_min=float(np.min([q['x'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])),
               turn=float(np.mean([q['heading'] for q in r])), absturn=float(np.mean([abs(q['heading']) for q in r])), n=len(r))
    if stats and kind.startswith('cell'):
        z = np.mean(np.exp(1j * np.array([q['lag'] for q in r]))); lag = float(np.angle(z))
        out.update(lag=lag, wavelength_seg=float(2 * np.pi / abs(lag)) if abs(lag) > 1e-3 else float('inf'), coherence=float(np.mean([q['coherence'] for q in r])), lag_agreement=float(abs(z)))
    return out


def main():
    import multiprocessing as mp
    mode, kind, seed, gens, pop = E('MODE', 'snake'), E('KIND', 'cell'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64'))
    sigma, lr, workers, ns, steps, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('WORKERS', '4')), int(E('NSEG', '12')), int(E('STEPS', '300')), E('TAG', '')
    ctrl = make(kind, ns); rng = np.random.default_rng(seed); init = E('INIT', '')
    theta = ctrl.init_serp(rng) if init == 'serp' else ctrl.init(rng); n = ctrl.n
    name = f'worm_{mode}_{kind}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(mode=mode, kind=kind, init=init, seed=seed, gens=gens, pop=pop, sigma=sigma, lr=lr, nseg=ns, steps=steps, nparams=n); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    with mp.Pool(workers) as pool:
        for gen in range(gens):
            if gen % 20 == 0:
                s = score(pool, kind, theta, mode, ns, steps, seeds=range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
                print(f"gen {gen:4d}  forward {s['x']:6.2f} m  sideways {s['absy']:5.2f}  {time.time() - t0:4.0f}s", flush=True)
            eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen
            res = pool.map(_work, [(kind, cand[ix], gseed, mode, ns, steps, 0.0, False) for ix in np.array_split(np.arange(pop), workers)])
            F = np.array([r['fit'] for ch in res for r in ch]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
            theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
        test = {f'{ns}_seg': score(pool, kind, theta, mode, ns, steps, stats=True)}
        if kind.startswith('cell'):
            for L in (6, 12, 20, 32): test[f'{L}_seg'] = score(pool, kind, theta, mode, L, steps, stats=True)
        for c in (-1.0, 1.0): test[f'cmd_{c:+.0f}'] = score(pool, kind, theta, mode, ns, steps, cmd=c, seeds=range(200_000, 200_010))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, mode=mode, nseg=ns)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = test[f'{ns}_seg']
    print(f"--- {name}: " + '; '.join(f"{k} {v['x']:.1f} m (sideways {v['absy']:.1f}, turn {v['turn']:+.2f})" for k, v in test.items()) +
          (f"; {ns} seg: lag {t['lag']:+.2f} rad/seg (wave length {t['wavelength_seg']:.1f} seg), coherence {t['coherence']:.2f}" if 'lag' in t else '') + f"; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
