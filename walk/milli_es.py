"""Millipede (milli.py) driven by a volume of identical segment cells, built from the crawler's learned leg skill.
   KIND=bend SEED=1 python milli_es.py

The controller is a 1-D volume along the body: one cell per segment, every cell runs the same weights and is wired only to
the cells in front and behind (and its two legs to each other). Each cell has two kinds of unit:
  legs  the crawler's 26-parameter leg rule (crawl_es.LegRule), unchanged in form: a phase oscillator per leg, coupled to the
        opposite leg and the same-side legs of the neighbouring segments, joint velocities from own phase and sensors.
        Only change: the "belly on the ground" input is the leg's own segment, not the whole body (it is local here).
  bend  one unit per body joint (13 parameters, shared): bend velocity = tanh(linear map of cos/sin of the phases of the 4
        legs on the two segments it joins, its own bend, the bends of the joints in front and behind, command, 1).
Kinds (what is trained; the leg skill comes from a trained 6-legged crawler, runs/crawl_leg_6_<src>.npz):
  frozen   leg skill copied unchanged, stiff body. Nothing is trained: does the small skill compose into a millipede as is?
  bend     leg skill frozen, only the new bend unit is trained (13). Composition: a new small skill on top of an old one.
  tune     leg skill as the starting point, legs and bend trained together (39).
  stiff    leg skill as the starting point, legs trained, stiff body (26). Control: does bending help?
  scratch  legs and bend from random weights (39). Control: does the transferred skill help?
Env: KIND, SEED (1..3), SRC (crawler run for the leg skill; default by seed: 1 -> crawl_leg_6_1, 2 -> crawl_leg_6_2,
     3 -> crawl_leg_6_0_smoke), NSEG (10), MIX (0; 1 = each generation draws 6, 10 or 14 segments), GENS (100), POP (64),
     SIGMA (0.1), LR (0.05), WORKERS (4), STEPS (300), TAG,
     WAVE (unset; e.g. 2,3,4,6,8 = each generation draws a wave length k in segments and fixes the leg rule's same-side
     phase offsets to -+2pi/k, as milli_knob.py does; those two offsets are then not trained, and the test adds each k).
Fitness: forward distance of the body centroid - 0.5 |sideways|, as in crawl_es.py. Same ES (antithetic, ranks, Adam).
After the search: 20 fresh seeds on 4, 6, 10, 16, 24 and 40 segments with the same weights; one leg removed (10 segments);
the gait (same-side phase lag per segment -> wave length in segments, left/right lag, duty factor, bend amplitude);
and an untrained steering probe (command +-1).
Antennae (theta of length 41, set up by milli_torch.py ANT=1): two whiskers at the head sense posts ahead-left and
ahead-right (world.World.sense, activation 0..1); the command becomes clip(cmd + tanh(w0 (right - left) + w1 (left + right))). -> runs/milli_<kind>_<seed><tag>.npz, results/milli_<kind>_<seed><tag>.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl_es, milli
from crawl import DT
E = os.environ.get
SRC = {1: 'crawl_leg_6_1', 2: 'crawl_leg_6_2', 3: 'crawl_leg_6_0_smoke'}
NB = 13


def wrap(x): return (x + np.pi) % (2 * np.pi) - np.pi


FOOD_K, EAT_R = 0.8, 1.0      # food seeking: command = clip(bearing error / FOOD_K); eaten when the head is within EAT_R


def food_course(rng, n=60):
    """A chain of food items: each 4-8 m from the previous one, in a random direction (the first from the start)."""
    p = np.zeros(2); out = []
    for _ in range(n):
        a = rng.uniform(-np.pi, np.pi); p = p + rng.uniform(4, 8) * np.array([np.cos(a), np.sin(a)]); out.append(p.copy())
    return np.array(out)


class SegVolume:
    """theta = [26 leg-rule weights | 13 bend weights]."""
    n = 26 + NB

    def init(self, rng, leg=None):
        lg = crawl_es.LegRule().init(rng) if leg is None else np.asarray(leg, float)
        return np.concatenate([lg, rng.standard_normal(NB) * 0.1])

    def reset(self, theta, rng, env):
        n = env.n; i = np.arange(n); self.side = env.side; self.ns = env.ns
        self.w0 = 2 * np.pi * 1.5 * np.exp(theta[0]); self.Fp = theta[1:6]; self.cw = theta[6:9]; self.cpsi = theta[9:12]
        self.W = theta[12:26].reshape(2, 7); self.Wb = theta[26:26 + NB]
        nb = np.stack([i ^ 1, i - 2, i + 2], 1); ok = (nb >= 0) & (nb < n); nb = np.where(ok, nb, 0)
        self.nb, self.ok = nb, ok & env.alive[nb]
        self.phi = rng.uniform(0, 2 * np.pi, n)

    def act(self, leg, bend, cmd=0.0):
        n = len(leg); c = cmd * self.side; sen = leg[:, :3]
        f = np.concatenate([sen, leg[:, 3:4], c[:, None]], 1)                      # own segment's belly, not the whole body's
        coup = (self.ok * self.cw * np.sin(self.phi[self.nb] - self.phi[:, None] - self.cpsi)).sum(1)
        self.phi = self.phi + (self.w0 * (1 + np.tanh(f @ self.Fp)) + 2 * np.pi * coup) * DT
        x = np.concatenate([np.cos(self.phi)[:, None], np.sin(self.phi)[:, None], sen, c[:, None], np.ones((n, 1))], 1)
        la = np.tanh(x @ self.W.T)
        cs, sn = np.cos(self.phi).reshape(-1, 2), np.sin(self.phi).reshape(-1, 2)            # per segment: (left, right)
        bp = np.concatenate([[0.0], bend, [0.0]])
        xb = np.concatenate([cs[:-1], sn[:-1], cs[1:], sn[1:], bend[:, None], bp[:-2, None], bp[2:, None],
                             np.full((self.ns - 1, 1), cmd), np.ones((self.ns - 1, 1))], 1)
        return la, np.tanh(xb @ self.Wb)


def load_leg(src): return np.load(f'{HERE}/runs/{src}.npz', allow_pickle=True)['theta']


def rollout(theta, seed, ns=10, steps=300, dead=(), cmd=0.0, stiff=False, record=False, stats=False, shape=None, course=None, reach=None, food=None):
    env = milli.Millipede(ns); env.stiff = stiff
    if shape is not None: env.set_shape(**shape)
    if course: import world; env.world = world.course(course, np.random.default_rng(int(seed) + 7))
    if reach is not None: env.reach = reach
    env.alive[list(dead)] = False
    leg, sb, bend, body = env.reset(int(seed)); rng = np.random.default_rng(int(seed) + 1); ctrl = SegVolume(); ctrl.reset(theta, rng, env)
    bel, tr, ph, gr, bd = 0.0, [], [], [], []; fk = 0; fall_t = None
    for t in range(steps):
        ce = cmd
        if food is not None:
            tg = food[min(fk, len(food) - 1)]; ce = float(np.clip(wrap(np.arctan2(tg[1] - env.pos[1], tg[0] - env.pos[0]) - env.th) / FOOD_K, -1, 1)); cmd = ce
        if len(theta) > 39:                                                                    # antennae (2 weights): steer away from posts
            an = env.world.sense(env.pos, env.th) if env.world is not None else np.zeros(2)
            ce = float(np.clip(cmd + np.tanh(theta[39] * (an[1] - an[0]) + theta[40] * (an[0] + an[1])), -1, 1))
        la, ba = ctrl.act(leg, bend, ce); leg, sb, bend, body, info = env.step(la, ba); bel += info['belly']
        if food is not None and ((env.pos - tg) ** 2).sum() < EAT_R ** 2: fk += 1
        if env.fallen and fall_t is None: fall_t = t
        if stats and t >= steps // 2: ph.append(ctrl.phi.copy()); gr.append(env.grip() > 0.5); bd.append(env.b.copy())
        if record: tr.append((env.pos.copy(), env.th, env.feet().copy(), env.grip().copy(), ctrl.phi.copy(), env.shape()[0].copy(), env.shape()[1].copy()))
    out = dict(x=float(info['x']), y=float(info['y']), heading=float(info['heading']), belly=bel / steps, fit=float(info['x'] - 0.5 * abs(info['y'])), fallen=bool(env.fallen), eaten=fk)
    if fall_t is not None: out['fall_t'] = fall_t
    if stats:
        ph = np.array(ph); al = env.alive; i = np.arange(env.n)
        same = [(i[k], i[k] + 2) for k in range(env.n - 2) if al[k] and al[k + 2]]
        lag = np.angle(np.mean([np.exp(1j * (ph[:, b] - ph[:, a])) for a, b in same])) if same else np.nan    # rear minus front
        opp = np.angle(np.mean([np.exp(1j * (ph[:, k + 1] - ph[:, k])) for k in range(0, env.n, 2) if al[k] and al[k + 1]]))
        coh = float(np.abs(np.mean([np.exp(1j * (wrap(ph[:, b] - ph[:, a]) - lag)) for a, b in same])))         # 1 = one fixed lag everywhere
        out.update(lag=float(lag), opp=float(opp), coherence=coh, duty=float(np.array(gr)[:, al].mean()), bend_amp=float(np.array(bd).std()) if ns > 1 else 0.0)
    if record: out['trace'] = tr; out['env'] = env
    return out


def _work(args):
    thetas, seed, ns, steps, dead, cmd, stiff, stats = args[:8]; shape = args[8] if len(args) > 8 else None; course = args[9] if len(args) > 9 else None
    reach = args[10] if len(args) > 10 else None
    return [rollout(th, seed, ns, steps, dead, cmd, stiff, stats=stats, shape=shape, course=course, reach=reach) for th in thetas]


def score(pool, theta, steps, ns=10, dead=(), cmd=0.0, stiff=False, seeds=range(200_000, 200_020), stats=False, shape=None, course=None, reach=None):
    r = [x[0] for x in pool.map(_work, [([theta], s, ns, steps, dead, cmd, stiff, stats, shape, course, reach) for s in seeds])]
    out = dict(x=float(np.mean([q['x'] for q in r])), x_min=float(np.min([q['x'] for q in r])), absy=float(np.mean([abs(q['y']) for q in r])),
               turn=float(np.mean([q['heading'] for q in r])), absturn=float(np.mean([abs(q['heading']) for q in r])), belly=float(np.mean([q['belly'] for q in r])),
               fell=float(np.mean([q['fallen'] for q in r])), n=len(r))
    if stats:
        lag = np.angle(np.mean(np.exp(1j * np.array([q['lag'] for q in r]))))
        out.update(lag=float(lag), lag_spread=float(1 - np.abs(np.mean(np.exp(1j * np.array([q['lag'] for q in r]))))),
                   wavelength_seg=float(2 * np.pi / abs(lag)) if abs(lag) > 1e-3 else float('inf'),
                   opp=float(np.angle(np.mean(np.exp(1j * np.array([q['opp'] for q in r]))))), coherence=float(np.mean([q['coherence'] for q in r])),
                   duty=float(np.mean([q['duty'] for q in r])), bend_amp=float(np.mean([q['bend_amp'] for q in r])))
    return out


def main():
    import multiprocessing as mp
    kind, seed, gens, pop = E('KIND', 'bend'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64'))
    sigma, lr, workers, ns, steps, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), int(E('WORKERS', '4')), int(E('NSEG', '10')), int(E('STEPS', '300')), E('TAG', '')
    wave = [int(q) for q in E('WAVE', '').split(',') if q]
    mix = int(E('MIX', '0')); tag = ('_mix' if mix else '') + ('_wave' if wave else '') + tag; src = E('SRC', SRC.get(seed, 'crawl_leg_6_1'))
    rng = np.random.default_rng(seed); ctrl = SegVolume()
    theta = ctrl.init(rng, None if kind == 'scratch' else load_leg(src))
    stiff = kind in ('frozen', 'stiff')
    mask = np.zeros(ctrl.n, bool)                                                         # which weights the search may change
    if kind == 'bend': mask[26:] = True
    elif kind in ('tune', 'scratch'): mask[:] = True
    elif kind == 'stiff': mask[:26] = True
    if wave: mask[10:12] = False
    if kind == 'frozen': gens = 0
    name = f'milli_{kind}_{seed}{tag}'; k = 1; base = name
    while os.path.exists(f'{HERE}/results/{name}.json'): k += 1; name = f'{base}_{k}'
    cfg = dict(kind=kind, seed=seed, src=None if kind == 'scratch' else src, gens=gens, pop=pop, sigma=sigma, lr=lr, nseg=ns, mix=mix, steps=steps,
               ntrained=int(mask.sum()), stiff=stiff, wave=wave); print(json.dumps(cfg), flush=True)
    nt = int(mask.sum()); m, v, b1, b2, hist, t0 = np.zeros(nt), np.zeros(nt), 0.9, 0.999, [], time.time()
    with mp.Pool(workers) as pool:
        for gen in range(gens):
            if gen % 20 == 0:
                s = score(pool, theta, steps, ns, stiff=stiff, seeds=range(100_000, 100_005)); hist.append(dict(gen=gen, **s))
                print(f"gen {gen:4d}  forward {s['x']:6.2f} m  sideways {s['absy']:5.2f}  belly down {s['belly']:4.0%}  {time.time() - t0:4.0f}s", flush=True)
            eps = rng.standard_normal((pop // 2, nt)); full = np.tile(theta, (pop, 1)); full[:, mask] += sigma * np.concatenate([eps, -eps])
            gseed = seed * 1_000_000 + gen; nsg = int(np.random.default_rng(gseed + 5).choice([6, 10, 14])) if mix else ns
            if wave:
                kw = int(np.random.default_rng(gseed + 7).choice(wave)); full[:, 10], full[:, 11] = -2 * np.pi / kw, 2 * np.pi / kw
            res = pool.map(_work, [(full[ix], gseed, nsg, steps, (), 0.0, stiff, False) for ix in np.array_split(np.arange(pop), workers)])
            F = np.array([r['fit'] for ch in res for r in ch]); rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
            g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
            theta = theta.copy(); theta[mask] += lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
        test = {}
        for L in (4, 6, 10, 16, 24, 40): test[f'{L}_seg'] = score(pool, theta, steps, L, stiff=stiff, stats=True)
        lost = [score(pool, theta, steps, ns, dead=(j,), stiff=stiff, seeds=range(200_000, 200_005)) for j in range(0, 2 * ns, 3)]
        test['one_leg_removed'] = dict(x=float(np.mean([q['x'] for q in lost])), x_each=[q['x'] for q in lost], absy=float(np.mean([q['absy'] for q in lost])), legs=list(range(0, 2 * ns, 3)))
        for kw in (sorted(set(wave) | {12}) if wave else ()):
            th = theta.copy(); th[10], th[11] = -2 * np.pi / kw, 2 * np.pi / kw; test[f'wave_{kw}'] = score(pool, th, steps, ns, stiff=stiff, stats=True)
        for c in (-1.0, 1.0): test[f'cmd_{c:+.0f}'] = score(pool, theta, steps, ns, cmd=c, stiff=stiff, seeds=range(200_000, 200_010))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind, nseg=ns, stiff=stiff)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    t = test['10_seg']
    print(f"--- {name}: " + '; '.join(f"{k} {v['x']:.1f} m" for k, v in test.items()) +
          f"; 10 seg: belly {t['belly']:.0%}, lag {t['lag']:+.2f} rad/seg (wavelength {t['wavelength_seg']:.1f} seg), L/R {t['opp']:+.2f}, duty {t['duty']:.2f}, bend {t['bend_amp']:.2f}; {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
