"""A "map lobe" paired with the dot-trained navigating brain (owner's idea, LOG 2026-12-02): can it learn to map and find routes?
  SEED=1 python maplobe.py
Three levels: lobe -> navigating brain -> body (the dot here; the frozen legs in the transplant test).
  The navigating brain (brain.py, runs/brain_<NAV>.npz, FROZEN) sees the target with two eyes and obstacles with three antennae and
  gives the turn command. Alone it heads for the target and dodges what its antennae feel; it has no memory.
  The lobe (trained here) is recurrent. It cannot steer. Its one output is an angle (-90 to +90 degrees) by which the target is
  shifted in the navigating brain's eyes: "aim to the left / right of the goal for now".
World that needs a route: home at the start, a goal 30 m away, and between them a wall shaped like a pocket (a "U" open towards
home, made of touching discs). One end of the wall is short (5-8 m from the middle), the other long (14-18 m); which side is short is
random, as is the direction of the goal. Heading straight for the goal leads into the pocket. Reaching the goal (2.5 m) switches the
target to home, and so on, back and forth, for SECS (30) seconds. So a creature that remembers which side was open can do
later trips faster than the first.
Lobe senses (11): the navigating brain's 5 senses; its own position from path integration (x, y relative to home, / 30) and
heading (sin, cos); which target is current (+1 goal, -1 home); touching (0/1).
Lobe: 11 inputs -> H (12) recurrent units, half of them slow (they change 5% per step, to hold things across trips) -> 1 output.
Score = trips completed + fraction of the current one - 0.3 per second touching.
Env: SEED, NAV (2), GENS (200), POP (64), K (4), H (12), SECS (30), TAG. Outputs runs/maplobe_<seed><tag>.npz, results/maplobe_<seed><tag>.json.
Tests (60 worlds): lobe; navigating brain alone; lobe with its memory wiped at every target switch; lobe with no memory at all;
time taken by trip 1, 2, 3, 4 (is trip 3 faster than trip 1?); the same on three sets of legs."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, brain as B
from crawl_target import LegGain, wrap
E = os.environ.get
DT, NI, DG, REACH, PENT = crawl.DT, 11, 30.0, 2.5, 0.3
LONG = float(E('LONG', '14'))   # the long end of the wall is LONG to LONG + 4 m from the middle. 14 in the first runs: all 3 lobes learned 'always go left', no memory needed.
                                # LONG=28 makes the wrong side cost about 60 m of extra path per trip, so remembering which side is open should pay.


def world(rng):
    a = rng.uniform(-np.pi, np.pi); u = np.array([np.cos(a), np.sin(a)]); l = np.array([-u[1], u[0]]); xw = rng.uniform(15, 19); short, long_ = rng.uniform(5, 8), rng.uniform(LONG, LONG + 4)
    lo, hi = (-long_, short) if rng.uniform() < 0.5 else (-short, long_); P = [(xw, y) for y in np.arange(lo, hi + 0.01, 2.2)]
    P += [(x, y) for y in (lo, hi) for x in np.arange(xw - 6.6, xw - 0.01, 2.2)]
    obs = np.array([[*(x * u + y * l), 1.5] for x, y in P]); return DG * u, obs, (1 if hi < -lo else -1)       # third = side of the short end (+1 = left of the home->goal line)


class Lobe:
    def __init__(self, H=12): self.H = H; self.n = H * (NI + H + 1) + H + 1; self.alpha = np.where(np.arange(H) < H // 2, 1.0, 0.05)

    def init(self, rng): H = self.H; return np.concatenate([rng.standard_normal(H * NI) * 0.5, rng.standard_normal(H * H) * 0.3, np.zeros(H), rng.standard_normal(H) * 0.1, [0.0]])

    def unpack(self, th): H = self.H; i = H * NI; j = i + H * H; return th[:i].reshape(H, NI), th[i:j].reshape(H, H), th[j:j + H], th[j + H:j + 2 * H], th[-1]


def run(lobe, theta, nav, nav_theta, seed, body='dot', legs=None, n_legs=6, secs=30, mode='lobe', record=False):
    """mode: 'lobe', 'nav' (navigating brain alone), 'wipe' (lobe memory reset at every target switch), 'nomem' (reset every step)."""
    rng = np.random.default_rng(int(seed) + 21); G, obs, side = world(rng); steps = int(secs / DT); home = np.zeros(2); T = G; goal = 1.0
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    if mode != 'nav': W, U, b, v, c0 = lobe.unpack(theta); h = np.zeros(lobe.H)
    pos, th, c, hit, touch, trips, times, t_last, tr, delta = np.zeros(2), 0.0, 0.0, False, 0, 0, [], 0, [], 0.0
    for t in range(steps):
        x5 = B.senses(pos, th, T, obs)
        if mode != 'nav':
            x = np.concatenate([x5, pos / DG, [np.sin(th), np.cos(th), goal, float(hit)]]); h = (1 - lobe.alpha) * h + lobe.alpha * np.tanh(W @ x + U @ h + b)
            delta = float(np.pi / 2 * np.tanh(v @ h + c0))
            if mode == 'nomem': h = h * 0
            d = T - pos; cd, sd = np.cos(delta), np.sin(delta); x5 = B.senses(pos, th, pos + np.array([cd * d[0] - sd * d[1], sd * d[0] + cd * d[1]]), obs)
        u = nav.act(nav_theta, x5)
        if body == 'dot':
            c += (u - c) * DT / B.TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, B.CMD, B.YAW) * DT; pos = pos + np.interp(ac, B.CMD, B.SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th = env.pos, env.th
        pos, hit = B.push_out(pos, obs); touch += hit
        if body == 'legs': env.pos = pos
        if np.hypot(*(T - pos)) < REACH:
            trips += 1; times.append((t - t_last) * DT); t_last = t; goal = -goal; T = G if goal > 0 else home
            if mode == 'wipe': h = h * 0
        if record: tr.append((pos.copy(), th, u, hit, delta, T.copy()) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
    frac = float(np.clip(1 - np.hypot(*(T - pos)) / DG, 0, 1)); out = dict(trips=trips, times=times, touch=touch / steps, side=side, score=trips + frac - PENT * touch * DT)
    if record: out.update(trace=tr, obs=obs, goal=G, env=env if body == 'legs' else None)
    return out


def test(lobe, theta, nav, nav_theta, seeds=range(200_000, 200_060), **kw):
    r = [run(lobe, theta, nav, nav_theta, s, **kw) for s in seeds]; tt = lambda k: [q['times'][k] for q in r if len(q['times']) > k]
    return dict(score=float(np.mean([q['score'] for q in r])), trips=float(np.mean([q['trips'] for q in r])), touch=float(np.mean([q['touch'] for q in r])), no_trip=float(np.mean([q['trips'] == 0 for q in r])),
                trip_time=[float(np.mean(tt(k))) if tt(k) else None for k in range(4)], trip_n=[len(tt(k)) for k in range(4)], n=len(r))


def main():
    seed, navs, gens, pop, K, H, secs, tag = int(E('SEED', '1')), int(E('NAV', '2')), int(E('GENS', '200')), int(E('POP', '64')), int(E('K', '4')), int(E('H', '12')), float(E('SECS', '30')), E('TAG', '')
    sigma, lr = 0.1, 0.05; z = np.load(f'{HERE}/runs/brain_{navs}.npz'); nav = B.Brain(int(z['H'])); nt = z['theta']
    lobe = Lobe(H); rng = np.random.default_rng(seed + 1700); theta = lobe.init(rng); n = lobe.n; name = f'maplobe_{seed}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    cfg = dict(long=LONG, seed=seed, nav=navs, gens=gens, pop=pop, K=K, H=H, secs=secs, nparams=n); print(json.dumps(cfg), flush=True)
    m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(lobe, theta, nav, nt, seeds=range(100_000, 100_012), secs=secs); hist.append(dict(gen=gen, **s))
            print(f"gen {gen:4d}  score {s['score']:5.2f}  trips {s['trips']:4.2f}  touching {s['touch']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([run(lobe, th, nav, nt, gseed + j, secs=secs)['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, H=H, nav=navs)
    out = {f'dot_{md}': test(lobe, theta, nav, nt, secs=secs, mode=md) for md in ('lobe', 'nav', 'wipe', 'nomem')}; out['dot_lobe_60s'] = test(lobe, theta, nav, nt, secs=60); out['dot_nav_60s'] = test(lobe, theta, nav, nt, secs=60, mode='nav')
    for ls in (1, 2, 3):
        legs = np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta']
        for md in ('lobe', 'nav'): out[f'legs{ls}_{md}'] = test(lobe, theta, nav, nt, seeds=range(200_000, 200_012), body='legs', legs=legs, secs=secs, mode=md)
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + '; '.join(f"{k} trips {q['trips']:.2f} (score {q['score']:.2f}, touch {q['touch']:.0%}, trip times {[None if x is None else round(x, 1) for x in q['trip_time']]})" for k, q in out.items()) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
