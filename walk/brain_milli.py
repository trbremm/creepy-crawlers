"""A brain trained on a dot first (owner's idea: "train the central nervous system first, then add to the leg control").
The dot moves for free: forward speed V and turn rate up to WMAX * command, like a walker that has learned to steer, so
only heading and obstacle handling have to be learned. Later the brain's command drives a legged body (milli_es.rollout).

World (all circles): boulders block (the dot slides along them), pits swallow it (centre inside a pit = fell), and walls
are rows of boulders with one opening. A goal lies ahead. Courses (field): 'boulders', 'pits', 'mixed', 'wall', 'all'.
Senses:
  eyes      NRAY rays from -FOV to +FOV around the heading, range RANGE: per ray, closeness (1 - distance / RANGE) of the
            nearest boulder and, separately, of the nearest pit (2 numbers per ray).
  antennae  two short feelers at +-30 degrees, reach 1.5 m: touching a boulder (0..1).
  goal      sine and cosine of the bearing to the goal.
Brains (flat parameter vectors, batched over a population):
  retina  a 1-D volume over the eye rays: every ray has the same small cell (2 hidden units) that sees its own ray, its two
          neighbouring rays and the goal; the turn command is the sum over rays of each cell's output weighted by a learned
          left/right weight (cells on the left push right and vice versa only if they learn to), plus a goal term.
          ~40 parameters for any number of rays.
  mlp     all senses -> 16 tanh units -> turn command and speed. Tied to the number of rays.
Fitness per episode: progress towards the goal (m) - 10 if it fell into a pit - 0.5 x time spent pressed against a boulder.
python brain_milli.py   (env KIND retina|mlp, SEED, COURSE, GENS 200, POP 64, EPIS 4, SIGMA 0.1, LR 0.05) -> runs/brain_*.npz"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
DTB, V, WMAX, RAD = 0.05, 4.0, 1.0, 0.5
NRAY, FOV, RANGE = 9, np.radians(70), 8.0
ANG = np.linspace(-FOV, FOV, NRAY)


def field(kind, rng, length=40.0):
    """Boulders (x, y, r) and pits (x, y, r) between the start (0, 0) and the goal (length, 0)."""
    bo, pi = [], []
    if kind in ('boulders', 'mixed', 'all'):
        for _ in range(int(rng.integers(6, 11))): bo.append((rng.uniform(5, length - 3), rng.uniform(-5, 5), rng.uniform(0.5, 1.5)))
    if kind in ('pits', 'mixed', 'all'):
        for _ in range(int(rng.integers(4, 8))): pi.append((rng.uniform(5, length - 3), rng.uniform(-5, 5), rng.uniform(0.6, 1.5)))
    if kind in ('wall', 'all'):
        xw = rng.uniform(12, 25); y0 = rng.choice([-1, 1]) * rng.uniform(1.5, 5.0)
        for y in np.arange(-12, 12.01, 0.8):
            if abs(y - y0) > 1.4: bo.append((xw, y, 0.45))
    return np.array(bo, float).reshape(-1, 3), np.array(pi, float).reshape(-1, 3), np.array([length, 0.0])


def ray_hits(p, hd, circ, angles, rng_max):
    """Distances along rays (B, R) from points p (B, 2) with headings hd (B,) to the nearest circle of circ (C, 3)."""
    B = len(p); out = np.full((B, len(angles)), rng_max)
    if len(circ) == 0: return out
    a = hd[:, None] + angles[None, :]; d = np.stack([np.cos(a), np.sin(a)], 2)                      # (B, R, 2)
    rel = circ[None, None, :, :2] - p[:, None, None, :]                                               # (B, 1, C, 2)
    along = (rel * d[:, :, None, :]).sum(3); perp2 = (rel ** 2).sum(3) - along ** 2; r2 = circ[None, None, :, 2] ** 2
    hit = (perp2 < r2) & (along > 0); t = along - np.sqrt(np.maximum(r2 - perp2, 0))
    t = np.where(hit, np.maximum(t, 0), rng_max); return np.minimum(out, t.min(2))


def senses(p, hd, bo, pi, goal):
    eb = 1 - ray_hits(p, hd, bo, ANG, RANGE) / RANGE; ep = 1 - ray_hits(p, hd, pi, ANG, RANGE) / RANGE
    an = 1 - ray_hits(p, hd, bo, np.radians([30, -30]), 1.5 + RAD) / (1.5 + RAD)
    g = np.arctan2(goal[1] - p[:, 1], goal[0] - p[:, 0]) - hd; g = (g + np.pi) % (2 * np.pi) - np.pi
    return eb, ep, an, np.stack([np.sin(g), np.cos(g)], 1)


class Retina:
    """Per ray: h = tanh(W1 [own boulder, own pit, left-neighbour boulder, right-neighbour boulder, left pit, right pit,
    goal sin, goal cos, 1]) (2 units); ray output = u . h * sin-like learned side weight (shared, times the ray's angle sign
    pattern sin(angle)); turn = tanh(sum_rays + k_g * goal sin + antennae term + bias)."""
    n = 2 * 9 + 2 + 2 + 3 + 2

    def init(self, rng): return rng.standard_normal(self.n) * 0.3

    def act(self, th, eb, ep, an, gs):
        B = len(eb); W1 = th[:, :18].reshape(B, 2, 9); u = th[:, 18:20]; side = th[:, 20:22]; kg = th[:, 22:25]; sp = th[:, 25:27]
        pad = lambda z: np.concatenate([np.zeros((B, 1)), z, np.zeros((B, 1))], 1)
        Pb, Pp = pad(eb), pad(ep)
        x = np.stack([eb, ep, Pb[:, :-2], Pb[:, 2:], Pp[:, :-2], Pp[:, 2:], np.repeat(gs[:, None, 0], NRAY, 1), np.repeat(gs[:, None, 1], NRAY, 1), np.ones_like(eb)], 2)
        h = np.tanh(np.einsum('brk,bjk->brj', x, W1)); o = np.einsum('brj,bj->br', h, u)                 # (B, R)
        s = np.sin(ANG)[None, :]; turn = (o * (side[:, :1] * s + side[:, 1:2] * np.abs(s))).sum(1)
        turn = np.tanh(turn + kg[:, 0] * gs[:, 0] + kg[:, 1] * (an[:, 1] - an[:, 0]) + kg[:, 2])
        speed = 1 / (1 + np.exp(-(sp[:, 0] + sp[:, 1] * (eb.max(1) + ep.max(1)))))                    # 0..1
        return turn, speed


class MLP:
    def __init__(self, h=16): self.h = h; self.ni = 2 * NRAY + 2 + 2; self.n = h * self.ni + h + 2 * h + 2

    def init(self, rng): return np.concatenate([rng.standard_normal(self.h * self.ni) / np.sqrt(self.ni), np.zeros(self.h), rng.standard_normal(2 * self.h) * 0.3, [0.0, 2.0]])

    def act(self, th, eb, ep, an, gs):
        B = len(eb); h, ni = self.h, self.ni; i = h * ni
        W1 = th[:, :i].reshape(B, h, ni); b1 = th[:, i:i + h]; W2 = th[:, i + h:i + h + 2 * h].reshape(B, 2, h); b2 = th[:, -2:]
        x = np.concatenate([eb, ep, an, gs], 1); z = np.tanh(np.einsum('bhk,bk->bh', W1, x) + b1); o = np.einsum('boh,bh->bo', W2, z) + b2
        return np.tanh(o[:, 0]), 1 / (1 + np.exp(-o[:, 1]))


def make(kind): return dict(retina=Retina, mlp=MLP)[kind]()


def run(brain, th, bo, pi, goal, steps=400, start_hd=None, record=False):
    """Batched dot episodes (one row of th per dot). Returns progress (m), fell (bool), pressed time (s), and a trace."""
    B = len(th); p = np.zeros((B, 2)); hd = np.zeros(B) if start_hd is None else start_hd.copy(); alive = np.ones(B, bool)
    d0 = np.linalg.norm(goal - p, axis=1); pressed = np.zeros(B); tr = []
    for t in range(steps):
        eb, ep, an, gs = senses(p, hd, bo, pi, goal); turn, speed = brain.act(th, eb, ep, an, gs)
        hd = hd + alive * WMAX * turn * DTB; v = alive * V * speed
        p = p + DTB * v[:, None] * np.stack([np.cos(hd), np.sin(hd)], 1)
        if len(bo):                                                                                    # boulders: push the dot back out
            rel = p[:, None, :] - bo[None, :, :2]; dist = np.sqrt((rel ** 2).sum(2)) + 1e-9; pen = bo[None, :, 2] + RAD - dist
            m = pen > 0; p = p + (np.where(m, pen, 0)[..., None] * rel / dist[..., None]).sum(1); pressed += DTB * m.any(1) * alive
        if len(pi):
            fell = (((p[:, None, :] - pi[None, :, :2]) ** 2).sum(2) < pi[None, :, 2] ** 2).any(1); alive &= ~fell
        alive &= np.linalg.norm(goal - p, axis=1) > 1.0
        if record: tr.append((p.copy(), hd.copy(), alive.copy()))
    prog = d0 - np.linalg.norm(goal - p, axis=1); fellv = np.zeros(B, bool)
    if len(pi): fellv = (((p[:, None, :] - pi[None, :, :2]) ** 2).sum(2) < pi[None, :, 2] ** 2).any(1)
    return prog, fellv, pressed, tr


def evaluate(brain, th, course, seeds, steps=400):
    out = []
    for s in seeds:
        bo, pi, goal = field(course, np.random.default_rng(s)); pr, fl, ps, _ = run(brain, th[None], bo, pi, goal, steps)
        out.append((pr[0], fl[0], ps[0]))
    a = np.array(out, float); return dict(progress=float(a[:, 0].mean()), fell=float(a[:, 1].mean()), pressed=float(a[:, 2].mean()),
                                          reached=float((a[:, 0] >= 39 - 1e-6).mean()), n=len(seeds))


def main():
    kind, seed, gens, pop, epis = E('KIND', 'retina'), int(E('SEED', '1')), int(E('GENS', '200')), int(E('POP', '64')), int(E('EPIS', '4'))
    sigma, lr, courses = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), E('COURSE', 'boulders,pits,mixed,wall,all').split(',')
    brain = make(kind); rng = np.random.default_rng(seed); theta = brain.init(rng); n = len(theta); tag = E('TAG', '')
    name = f'brain_{kind}_{seed}{tag}'; cfg = dict(kind=kind, seed=seed, gens=gens, pop=pop, epis=epis, sigma=sigma, lr=lr, courses=courses, nparams=n, V=V, WMAX=WMAX)
    print(json.dumps(cfg), flush=True); m, v, hist, t0 = np.zeros(n), np.zeros(n), [], time.time()
    for g in range(gens):
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); F = np.zeros(pop)
        for e in range(epis):
            cr = np.random.default_rng(seed * 1_000_000 + g * 10 + e); bo, pi, goal = field(courses[e % len(courses)] if epis >= len(courses) else str(cr.choice(courses)), cr)
            pr, fl, ps, _ = run(brain, cand, bo, pi, goal); F += pr - 10 * fl - 0.5 * ps
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        gr = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = 0.9 * m + 0.1 * gr; v = 0.999 * v + 0.001 * gr * gr
        theta = theta + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v / (1 - 0.999 ** (g + 1))) + 1e-8)
        if g % 25 == 0 or g == gens - 1:
            s = evaluate(brain, theta, 'all', range(100_000, 100_010)); hist.append(dict(gen=g, **s))
            print(f"gen {g:4d}  'all' course: progress {s['progress']:5.1f} m  reached {s['reached']:4.0%}  fell {s['fell']:4.0%}  pressed {s['pressed']:4.1f}s  {time.time() - t0:4.0f}s", flush=True)
    test = {c: evaluate(brain, theta, c, range(200_000, 200_030)) for c in ('open', 'boulders', 'pits', 'mixed', 'wall', 'all')}
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{c} {q['progress']:.1f} m, reached {q['reached']:.0%}, fell {q['fell']:.0%}" for c, q in test.items()), flush=True)


if __name__ == '__main__':
    main()
