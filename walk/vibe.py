"""Floor vibrations (owner's idea: "perception based on vibrations, sound through the floor"), first on the dot (brain first).
A dot forages: food smell gives the bearing to one food item at a time (eaten within 1 m, then a new one 6-12 m away in
a random direction). A predator starts 12-18 m away in a random direction and walks at THREAT_V straight at the dot
(slower than the dot's 4 m/s at full speed). Caught = predator within 1 m: the episode ends for that dot.
Senses:
  smell      sine and cosine of the bearing to the food.
  eyes       NRAY rays over +-70 deg ahead: closeness of the predator if a ray hits it (radius 0.5). Blind behind.
  vibration  6 "feet" on a 2.4 m x 0.8 m body (3 pairs, like the 3-segment millipede). The predator's footfalls (4 per
             second) shake the floor; each foot gets amplitude 1 / (1 + d^2 / 4) of its distance d to the predator, with
             5% noise, and holds it in a leaky trace (half-life about 0.2 s) between footfalls. Wave travel time is
             ignored: only how loud each foot hears it (near-field amplitude differences across the body), not timing.
Brains (flat vectors, batched):
  eyes     MLP (16 hidden) on smell + eyes. No vibration.
  vol2     two-stage volume (Vol2): shared foot cell, summed over feet, then a small central cell. vol2np: same without
           the rel*x, rel*y inputs.
  oracle   control: like eyes, plus the predator's true bearing (sin, cos) and closeness 1 / (1 + d^2 / 25) from anywhere.
  mlp      MLP (16 hidden) on smell + eyes + the 6 foot signals (log-amplitude relative to the body mean) + loudness.
  vol      a volume over the feet: every foot runs the same cell (2 hidden units) on [its relative log-amplitude, its
           position x, y, overall loudness] and outputs a turn vote and an alarm vote. alarm = sigmoid(sum of alarm votes);
           turn = tanh((1 - alarm) * k * food sine + sum of turn votes + eye term (left minus right) + bias);
           speed = sigmoid(a + b * alarm + c * food cosine). Any number of feet.
  vols     the same volume with bilateral symmetry: each foot's cell sees |y| (not which side it is on) and feet on the
           left and right cast opposite turn votes, as mirrored left/right wiring would.
Fitness: food eaten - 5 x caught. 30 s episodes.
python vibe.py (env KIND eyes|mlp|vol, SEED, GENS 200, POP 64, EPIS 4, THREAT_V 3.0) -> runs/vibe_*.npz, results/vibe_*.json"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from brain_milli import ray_hits, ANG, NRAY, DTB, V, WMAX
E = os.environ.get
THREAT_V, T_EP = float(E('THREAT_V', '3.0')), 30.0
FEET = np.array([[0.8, 0.4], [0.8, -0.4], [0.0, 0.4], [0.0, -0.4], [-0.8, 0.4], [-0.8, -0.4]])
DECAY = 0.5 ** (DTB / 0.2)
VNORM = int(E('VNORM', '1'))    # 1: foot signals scaled to order 1 (rel x 5, loudness 1 + log / 5); 0: raw (first runs)


def wrapa(a): return (a + np.pi) % (2 * np.pi) - np.pi


class MLP:
    def __init__(self, vib, h=16, oracle=False): self.vib, self.h, self.oracle = vib, h, oracle; self.ni = 2 + NRAY + (len(FEET) + 1 if vib else 0) + (3 if oracle else 0); self.n = h * self.ni + h + 2 * h + 2

    def init(self, rng): return np.concatenate([rng.standard_normal(self.h * self.ni) / np.sqrt(self.ni), np.zeros(self.h), rng.standard_normal(2 * self.h) * 0.3, [0.0, 2.0]])

    def act(self, th, sm, ey, rel, loud):
        B = len(sm); h, ni = self.h, self.ni; i = h * ni
        W1 = th[:, :i].reshape(B, h, ni); b1 = th[:, i:i + h]; W2 = th[:, i + h:i + h + 2 * h].reshape(B, 2, h); b2 = th[:, -2:]
        x = np.concatenate([sm, ey] + ([rel, loud[:, None]] if self.vib else []) + ([ORACLE[0]] if self.oracle else []), 1)
        z = np.tanh(np.einsum('bhk,bk->bh', W1, x) + b1); o = np.einsum('boh,bh->bo', W2, z) + b2
        return np.tanh(o[:, 0]), 1 / (1 + np.exp(-o[:, 1])), None


class Vol:
    nin = 5                                                                 # rel, x, y, loudness, 1
    n = 2 * 5 + 2 * 2 + 1 + 2 + 1 + 3                                       # W1, W2 (turn, alarm votes), k_food, eye (L-R, max), bias, speed

    def __init__(self, sym=False): self.sym = sym

    def init(self, rng): return np.concatenate([rng.standard_normal(14) * 0.5, [1.5], [0.0, 0.0], [0.0], [2.0, 0.0, 0.0]])

    def act(self, th, sm, ey, rel, loud):
        B, F = len(sm), len(FEET); W1 = th[:, :10].reshape(B, 2, 5); W2 = th[:, 10:14].reshape(B, 2, 2)
        kf, ke, bias, sp = th[:, 14], th[:, 15:17], th[:, 17], th[:, 18:21]
        x = np.stack([rel, np.broadcast_to(FEET[:, 0], (B, F)), np.broadcast_to(FEET[:, 1], (B, F)), np.repeat(loud[:, None], F, 1), np.ones((B, F))], 2)
        if self.sym: x = x * np.array([1, 1, 0, 1, 1])[None, None]; x[:, :, 2] = np.abs(FEET[:, 1])[None]   # cell sees |y| only
        h = np.tanh(np.einsum('bfk,bjk->bfj', x, W1)); v = np.einsum('bfj,boj->bfo', h, W2)          # (B, F, 2)
        if self.sym: v = v * np.stack([np.sign(FEET[:, 1]), np.ones(len(FEET))], 1)[None]            # left and right feet vote opposite turns
        alarm = 1 / (1 + np.exp(-v[:, :, 1].sum(1))); s = np.sin(ANG)[None]
        eye = ke[:, 0] * (ey * s).sum(1) + ke[:, 1] * ey.max(1)
        turn = np.tanh((1 - alarm) * kf * sm[:, 0] + v[:, :, 0].sum(1) + eye + bias)
        speed = 1 / (1 + np.exp(-(sp[:, 0] + sp[:, 1] * alarm + sp[:, 2] * sm[:, 1])))
        return turn, speed, alarm


class Vol2:
    """Two-stage volume: every foot runs the same cell (4 tanh units) on [rel, x, y, (rel*x, rel*y if prod), 1]; the
    cells' outputs are summed over feet (pooling, any number of feet) and a small central cell (8 tanh units) combines
    the pooled foot features with loudness, smell and the eyes (left-minus-right, max) into turn and speed."""
    def __init__(self, prod=True): self.prod = prod; self.ni = 6 if prod else 4; self.nc = 4 + 1 + 2 + 2; self.n = 4 * self.ni + 8 * self.nc + 8 + 16 + 2

    def init(self, rng):
        return np.concatenate([rng.standard_normal(4 * self.ni) / np.sqrt(self.ni), rng.standard_normal(8 * self.nc) / np.sqrt(self.nc), np.zeros(8), rng.standard_normal(16) * 0.3, [0.0, 2.0]])

    def act(self, th, sm, ey, rel, loud):
        B, F = len(sm), len(FEET); i = 4 * self.ni; W1 = th[:, :i].reshape(B, 4, self.ni); j = i + 8 * self.nc
        Wc = th[:, i:j].reshape(B, 8, self.nc); bc = th[:, j:j + 8]; Wo = th[:, j + 8:j + 24].reshape(B, 2, 8); bo = th[:, -2:]
        X, Y = np.broadcast_to(FEET[:, 0], (B, F)), np.broadcast_to(FEET[:, 1], (B, F))
        cols = [rel, X, Y] + ([rel * X, rel * Y] if self.prod else []) + [np.ones((B, F))]
        P = np.tanh(np.einsum('bfk,bjk->bfj', np.stack(cols, 2), W1)).sum(1)                       # pooled foot features (B, 4)
        s = np.sin(ANG)[None]; c = np.concatenate([P, loud[:, None], sm, (ey * s).sum(1, keepdims=True), ey.max(1, keepdims=True)], 1)
        z = np.tanh(np.einsum('bhk,bk->bh', Wc, c) + bc); o = np.einsum('boh,bh->bo', Wo, z) + bo
        return np.tanh(o[:, 0]), 1 / (1 + np.exp(-o[:, 1])), P


ORACLE = [None]                                                             # control: true predator bearing (sin, cos) and closeness


def make(kind): return dict(eyes=lambda: MLP(False), mlp=lambda: MLP(True), vol=Vol, vols=lambda: Vol(True), vol2=Vol2, vol2np=lambda: Vol2(False), oracle=lambda: MLP(False, oracle=True))[kind]()


def setup(rng, B):
    """Same world for all B dots: threat start and the food sequence."""
    a = rng.uniform(-np.pi, np.pi); r = rng.uniform(12, 18); thr = np.array([r * np.cos(a), r * np.sin(a)])
    food = rng.uniform(6, 12, 40)[:, None] * np.stack([np.cos(q := rng.uniform(-np.pi, np.pi, 40)), np.sin(q)], 1)
    return thr, food, rng.standard_normal((int(T_EP / DTB), B, len(FEET))) * 0.05


def run(brain, th, thr0, food, noise, record=False):
    B = len(th); p = np.zeros((B, 2)); hd = np.zeros(B); alive = np.ones(B, bool); tp = np.repeat(thr0[None], B, 0)
    fk = np.zeros(B, int); base = np.zeros((B, 2)); trace = np.zeros((B, len(FEET))); caught_t = np.full(B, T_EP); tr = []
    for t in range(int(T_EP / DTB)):
        tg = base + food[np.minimum(fk, len(food) - 1)]
        g = wrapa(np.arctan2(tg[:, 1] - p[:, 1], tg[:, 0] - p[:, 0]) - hd); sm = np.stack([np.sin(g), np.cos(g)], 1)
        ey = _eyes(p, hd, tp)
        c, s = np.cos(hd), np.sin(hd); fw = p[:, None, :] + FEET[None, :, 0:1] * np.stack([c, s], 1)[:, None, :] + FEET[None, :, 1:2] * np.stack([-s, c], 1)[:, None, :]
        d2 = ((fw - tp[:, None, :]) ** 2).sum(2)
        if t % 5 == 0: trace = np.maximum(trace * DECAY, (1 / (1 + d2 / 4)) * (1 + noise[t]))
        else: trace = trace * DECAY
        la = np.log(trace + 1e-6); rel = la - la.mean(1, keepdims=True); loud = trace.mean(1)
        if VNORM: rel = 5 * rel; loud = np.clip(1 + np.log(loud + 1e-6) / 5, 0, 1)        # scale to order 1
        b = wrapa(np.arctan2(tp[:, 1] - p[:, 1], tp[:, 0] - p[:, 0]) - hd); ORACLE[0] = np.stack([np.sin(b), np.cos(b), 1 / (1 + ((tp - p) ** 2).sum(1) / 25)], 1)
        turn, speed, alarm = brain.act(th, sm, ey, rel, loud)
        hd = hd + alive * WMAX * turn * DTB; p = p + alive[:, None] * DTB * (V * speed)[:, None] * np.stack([np.cos(hd), np.sin(hd)], 1)
        dv = p - tp; dist = np.sqrt((dv ** 2).sum(1)) + 1e-9; tp = tp + alive[:, None] * DTB * THREAT_V * dv / dist[:, None]
        ate = alive & (((p - tg) ** 2).sum(1) < 1.0); base[ate] = tg[ate]; fk += ate
        got = alive & (dist < 1.0); caught_t[got] = t * DTB; alive &= ~got
        if record: tr.append((p.copy(), hd.copy(), tp.copy(), tg.copy(), alive.copy(), None if alarm is None else alarm.copy(), trace.copy()))
    return fk, ~alive, caught_t, tr


def _eyes(p, hd, tp):
    """Predator closeness per eye ray (B, NRAY), each dot with its own predator."""
    a = hd[:, None] + ANG[None]; d = np.stack([np.cos(a), np.sin(a)], 2); rel = (tp - p)[:, None, :]
    along = (rel * d).sum(2); perp2 = (rel ** 2).sum(2) - along ** 2; hit = (perp2 < 0.25) & (along > 0) & (along < 8.0)
    return np.where(hit, 1 - np.maximum(along - np.sqrt(np.maximum(0.25 - perp2, 0)), 0) / 8.0, 0.0)


def evaluate(brain, th, seeds):
    r = [run(brain, th[None], *setup(np.random.default_rng(s), 1)) for s in seeds]
    eat = np.array([q[0][0] for q in r]); cau = np.array([q[1][0] for q in r]); ct = np.array([q[2][0] for q in r])
    return dict(food=float(eat.mean()), caught=float(cau.mean()), survive_s=float(ct.mean()), n=len(seeds))


def main():
    kind, seed, gens, pop, epis = E('KIND', 'vol'), int(E('SEED', '1')), int(E('GENS', '200')), int(E('POP', '64')), int(E('EPIS', '4'))
    sigma, lr, tag = float(E('SIGMA', '0.1')), float(E('LR', '0.05')), E('TAG', '')
    brain = make(kind); rng = np.random.default_rng(seed); theta = brain.init(rng); n = len(theta)
    name = f'vibe_{kind}_{seed}{tag}'; cfg = dict(vnorm=VNORM, kind=kind, seed=seed, gens=gens, pop=pop, epis=epis, sigma=sigma, lr=lr, nparams=n, threat_v=THREAT_V, V=V, WMAX=WMAX)
    print(json.dumps(cfg), flush=True); m, v, hist, t0 = np.zeros(n), np.zeros(n), [], time.time()
    for g in range(gens):
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); F = np.zeros(pop)
        for e in range(epis):
            fk, cau, _, _ = run(brain, cand, *setup(np.random.default_rng(seed * 1_000_000 + g * 10 + e), pop)); F += fk - 5 * cau
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        gr = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = 0.9 * m + 0.1 * gr; v = 0.999 * v + 0.001 * gr * gr
        theta = theta + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v / (1 - 0.999 ** (g + 1))) + 1e-8)
        if g % 25 == 0 or g == gens - 1:
            s = evaluate(brain, theta, range(100_000, 100_020)); hist.append(dict(gen=g, **s))
            print(f"gen {g:4d}  food {s['food']:5.1f}  caught {s['caught']:4.0%}  survived {s['survive_s']:4.1f}s  {time.time() - t0:4.0f}s", flush=True)
    test = evaluate(brain, theta, range(200_000, 200_100))
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, kind=kind)
    json.dump(dict(config=cfg, history=hist, test=test, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: food {test['food']:.1f}, caught {test['caught']:.0%}, survived {test['survive_s']:.1f} s (100 episodes)", flush=True)


if __name__ == '__main__':
    main()
