"""Foraging brain: sense-based steering driven by hunger and fear (owner's direction, LOG 2026-12-02).
  SEED=1 python forage.py          train on the dot creature, then test on the dot and, unchanged, on the legged crawler
World (no compass, no target bearing): NFOOD food items scattered within R_WORLD of the start; one eaten (within 1.5 m) reappears
somewhere else. NOBS round obstacles (body is pushed out, as before). One predator: it wanders slowly (1.5 m/s) until the creature
is within 12 m, then chases at VT (3.5 m/s) until the creature is more than 18 m away. Within 1.5 m = caught, the episode ends.
Senses, all short-range and relative to the body:
  2 food eyes and 2 danger eyes (45 degrees left / right): each sees only things within SEE (15 m) and in front of the eye;
     brightness = max over things of (1 - distance / SEE) * max(0, cos(angle between eye axis and thing)).
  3 antennae (25 degrees left, ahead, right, 6 m) for obstacles.
  2 internal drives: hunger (0 just after eating, rises to 1 over 20 s) and fear (jumps to the brightest danger-eye value, then fades with a 3 s time constant).
Brain: 9 inputs -> H (8) recurrent tanh units (they also see their own previous state, so the creature can remember and search)
-> 1 turn command.  H * (9 + H + 1) + H + 1 parameters (153 for H = 8).
The dot body answers the turn command like the trained legs (brain.py). Score of an episode = food eaten - PEN (5) if caught.
Env: SEED, GENS (300), POP (64), K (2 worlds per candidate), H (8), SECS (30), TAG. Outputs runs/forage_<seed><tag>.npz, results/forage_<seed><tag>.json.
Tests (20 worlds of 60 s): the dot; eyes off; danger eyes off; memory off (hidden state reset every step); no predator;
a random-turn walker and a straight walker as baselines; and the same brain on three sets of trained legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, crawl_obst as co
from brain import CMD, YAW, SPD, TAU, ANT, ANTL, push_out
from crawl_target import LegGain
E = os.environ.get
DT, RB = crawl.DT, co.RB
R_WORLD, NFOOD, NOBS, SEE, EAT, VT, EYES = 45.0, 14, 25, 15.0, 1.5, 3.5, np.deg2rad([45.0, -45.0])
PEN = float(E('PEN', '5'))
# REVIEW 09:30, to give the drives something to do. STARVE = seconds at hunger 1 after which the creature starves (episode ends, costs PEN; 0 = off;
# hunger then starts at a random level). SATED = s in [0, 1]: a food item is worth (1 - s) + s * hunger, so eating when full pays less (0 = always 1).
STARVE, SATED = float(E('STARVE', '0')), float(E('SATED', '0'))


def eye(pos, th, P):
    """Brightness of the left and right eye for points P (k, 2)."""
    if not len(P): return np.zeros(2)
    d = P - pos; dist = np.hypot(d[:, 0], d[:, 1]); ang = np.arctan2(d[:, 1], d[:, 0]) - th
    return (np.clip(1 - dist / SEE, 0, 1)[None, :] * np.maximum(0, np.cos(ang[None, :] - EYES[:, None]))).max(1)


def antennae(pos, th, obs):
    if not len(obs): return np.zeros(3)
    ang = th + ANT; u = np.stack([np.cos(ang), np.sin(ang)], 1); w = obs[None, :, :2] - pos[None, None, :]; rr = (obs[:, 2] + 0.8 * RB)[None, :]
    pr = (w * u[:, None, :]).sum(2); disc = rr ** 2 - (w ** 2).sum(2) + pr ** 2; sq = np.sqrt(np.maximum(disc, 0))
    t = np.where((disc >= 0) & (pr + sq > 0), np.maximum(pr - sq, 0), np.inf); return np.clip(1 - t.min(1) / ANTL, 0, 1)


class RBrain:
    NI = 9

    def __init__(self, H=8): self.H = H; self.n = H * (self.NI + H + 1) + H + 1

    def init(self, rng):
        H = self.H; return np.concatenate([rng.standard_normal(H * self.NI) * 0.5, rng.standard_normal(H * H) * 0.3, np.zeros(H), rng.standard_normal(H) * 0.5, [0.0]])

    def unpack(self, th):
        H, NI = self.H, self.NI; i = H * NI; return th[:i].reshape(H, NI), th[i:i + H * H].reshape(H, H), th[i + H * H:i + H * H + H], th[i + H * H + H:i + H * H + 2 * H], th[-1]


def new_food(rng, pos, obs, k=1):
    out = []
    for _ in range(100_000 * k):   # was `while`: same risk as creature.spot (LOG 2026-12-04 17:20; REVIEW 20:40 #2), e.g. a non-finite position
        if len(out) >= k: break
        a, d = rng.uniform(0, 2 * np.pi), R_WORLD * np.sqrt(rng.uniform()); p = pos * 0 + d * np.array([np.cos(a), np.sin(a)])
        if np.hypot(*(p - pos)) > 6 and (not len(obs) or (np.hypot(obs[:, 0] - p[0], obs[:, 1] - p[1]) > obs[:, 2] + 1.5).all()): out.append(p)
    while len(out) < k: a = rng.uniform(0, 2 * np.pi); out.append(10.0 * np.array([np.cos(a), np.sin(a)]))   # fallback: 10 m from the world centre
    return np.array(out)


def run(brain, theta, seed, body='dot', legs=None, n_legs=6, secs=30, eyes=True, danger=True, memory=True, predator=True, policy='brain', record=False, nfood=NFOOD, hunger_clamp=None, fear_clamp=None):
    rng = np.random.default_rng(int(seed) + 7); steps = int(secs / DT)
    obs = co.field(rng, np.array([1e6, 1e6]), NOBS); food = new_food(rng, np.zeros(2), obs, nfood)
    a = rng.uniform(0, 2 * np.pi); X = rng.uniform(20, 35) * np.array([np.cos(a), np.sin(a)]); xh = rng.uniform(0, 2 * np.pi); chase = False
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    if policy == 'brain': W, U, b, v, c0 = brain.unpack(theta); h = np.zeros(brain.H)
    pos, th, c, hunger, fear, eaten, caught, touch, tr, u, t = np.zeros(2), 0.0, 0.0, 0.0, 0.0, 0, False, 0, [], 0.0, 0
    value, starve_t, starved = 0.0, 0.0, False
    if STARVE: hunger = float(np.random.default_rng(int(seed) + 8).uniform())
    for t in range(steps):
        ef = eye(pos, th, food) if eyes else np.zeros(2); ed = eye(pos, th, X[None, :]) if (danger and predator and eyes) else np.zeros(2)
        fear = max(fear * (1 - DT / 3.0), float(ed.max())); hunger = min(1.0, hunger + DT / 20.0)
        if policy == 'brain':
            x = np.concatenate([ef, ed, antennae(pos, th, obs), [hunger if hunger_clamp is None else hunger_clamp, fear if fear_clamp is None else fear_clamp]]); h = np.tanh(W @ x + U @ (h if memory else h * 0) + b); u = float(np.tanh(v @ h + c0))
        elif policy == 'random':
            if t % 50 == 0: u = float(rng.uniform(-0.6, 0.6))
        else: u = 0.0
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; pos = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th = env.pos, env.th
        pos, hit = push_out(pos, obs); touch += hit
        if body == 'legs': env.pos = pos
        d = np.hypot(food[:, 0] - pos[0], food[:, 1] - pos[1]); j = int(d.argmin())
        if d[j] < EAT: eaten += 1; value += (1 - SATED) + SATED * hunger; hunger = 0.0; food[j] = new_food(rng, pos, obs)[0]
        if predator:
            e = pos - X; dist = float(np.hypot(*e)); chase = dist < 12 or (chase and dist < 18)
            if chase: X = X + e / max(dist, 1e-9) * VT * DT
            else:
                xh += rng.normal(0, 0.15); X = X + 1.5 * DT * np.array([np.cos(xh), np.sin(xh)])
                if np.hypot(*X) > R_WORLD: xh = np.arctan2(-X[1], -X[0])
            if np.hypot(*(pos - X)) < 1.5: caught = True
        if record: tr.append((pos.copy(), th, u, hit, food.copy(), X.copy(), hunger, fear, chase) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
        starve_t = starve_t + DT if hunger >= 1.0 else 0.0
        if STARVE and starve_t >= STARVE: starved = True
        if caught or starved: break
    out = dict(eaten=eaten, caught=caught, alive_s=(t + 1) * DT, touch=touch / (t + 1), starved=starved, value=value, fit=value - PEN * (caught or starved))
    if record: out.update(trace=tr, obs=obs, env=env if body == 'legs' else None)
    return out


def test(brain, theta, seeds=range(200_000, 200_020), secs=60, **kw):
    r = [run(brain, theta, s, secs=secs, **kw) for s in seeds]; al = sum(q['alive_s'] for q in r)
    return dict(food_per_min=float(60 * sum(q['eaten'] for q in r) / al), caught=float(np.mean([q['caught'] for q in r])), starved=float(np.mean([q['starved'] for q in r])), value_per_min=float(60 * sum(q['value'] for q in r) / al), alive_s=float(al / len(r)), touch=float(np.mean([q['touch'] for q in r])), n=len(r))


def main():
    seed, gens, pop, K, H, secs, tag = int(E('SEED', '1')), int(E('GENS', '300')), int(E('POP', '64')), int(E('K', '2')), int(E('H', '8')), float(E('SECS', '30')), E('TAG', ''); TF = int(E('TRAINFOOD', '40'))   # food items while training (REVIEW 08:10: 14 gives mostly zero scores); tests use NFOOD
    sigma, lr = 0.1, 0.05; brain = RBrain(H); rng = np.random.default_rng(seed + 1100); theta = brain.init(rng); n = brain.n; name = f'forage_{seed}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(seed=seed, gens=gens, pop=pop, K=K, H=H, secs=secs, pen=PEN, nparams=n, nfood=NFOOD, trainfood=TF, nobs=NOBS, see=SEE, starve=STARVE, sated=SATED); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0, ties = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time(), []
    for gen in range(gens + 1):
        if gen % 20 == 0:
            s = test(brain, theta, seeds=range(100_000, 100_006), secs=secs); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  dot: food per minute {s['food_per_min']:5.2f}  caught {s['caught']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([run(brain, th, gseed + j, secs=secs, nfood=TF)['fit'] for j in range(K)]) for th in cand])
        if gen < 10 or gen % 20 == 0: ties.append(dict(gen=gen, zero=float(np.mean(F == 0)), distinct=int(len(np.unique(F)))))
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, H=H)
    out = dict(dot=test(brain, theta), dot_eyes_off=test(brain, theta, eyes=False), dot_danger_eyes_off=test(brain, theta, danger=False), dot_memory_off=test(brain, theta, memory=False),
               dot_no_predator=test(brain, theta, predator=False), dot_hunger_0=test(brain, theta, hunger_clamp=0.0), dot_hunger_1=test(brain, theta, hunger_clamp=1.0), dot_fear_0=test(brain, theta, fear_clamp=0.0), dot_dense_40=test(brain, theta, nfood=40), random_walker=test(brain, theta, policy='random'), straight_walker=test(brain, theta, policy='straight'))
    for ls in (1, 2, 3):
        legs = np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta']; out[f'legs{ls}'] = test(brain, theta, seeds=range(200_000, 200_010), body='legs', legs=legs)
    out['legs3_12legs'] = test(brain, theta, seeds=range(200_000, 200_005), body='legs', legs=legs, n_legs=12)
    json.dump(dict(config=cfg, history=hist, ties=ties, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} {q['food_per_min']:.1f} food/min, caught {q['caught']:.0%}, starved {q['starved']:.0%}" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
