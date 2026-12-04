"""One creature made of the separately trained skill brains (owner: "I would like that", LOG 2026-12-02 23:45).
  python creature.py            run the comparison below and write results/creature_v1.json
Nothing is trained here. Six skill brains from skills.py (seek, avoid, flee, listen, trail, warm), each trained alone in its own
little world, are put in ONE body in ONE world that has everything at once, and a hand-written arbiter decides, every step,
which brain's command goes to the body.
World (60 s, radius 45 m): 12 food items; 30 obstacles; one predator (wanders at 1.5 m/s, chases at 3.5 m/s within 12 m, gives up
beyond 18 m; within 1.5 m = caught, the day ends); a chirping "mate" 20-35 m away (reaching it within 2 m: it moves elsewhere);
a wiggly scent trail with a food cache at each end (taking one removes the trail and lays a new one elsewhere); a warm spot.
The creature gets cold (0 -> 1 in 40 s; within 3 m of the warm spot it is warm again) and hungry (0 -> 1 in 20 s).
Points: food 1, cache 5, mate 3, - 0.1 for every second spent fully cold; being caught ends the day (no more points).
Attention: every skill brain was trained with only its own sense switched on. So the arbiter also decides what a brain SEES:
the chosen brain gets its own sense channels and zeros elsewhere (mask). `nomask` shows what happens without that.
Arbiter `switch` (first rule that applies wins):
  1 predator within 13 m (danger nearness > 0.35)        -> flee
  2 an antenna feels something within 3 m (> 0.5)        -> avoid
  3 cold > 0.6                                           -> warm
  4 scent at either tip > 0.15                           -> trail
  5 hunger < 0.3 and the chirp is heard (ear > 0.02)     -> listen
  6 otherwise                                            -> seek (the nearest food)
Arbiter `blend`: the same rules pick which skills are "wanted" (every rule that applies, plus seek), and their turn commands are
averaged. This is the superposition question: does adding commands work, or must one skill own the body?
Conditions: switch; blend; switch without masking; switch with one skill removed (6 of them); seek alone; straight and random walkers.
Three creatures (skill brains of seed 1, 2, 3), N worlds each on the dot; `switch` also on the three leg sets."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, crawl_obst as co, skills as S
from brain import CMD, YAW, SPD, TAU
from crawl_target import LegGain
E = os.environ.get
DT, RW = crawl.DT, 45.0
REFRACT = float(E('REFRACT', '0'))   # > 0: after a visit the mate moves and stays silent (and does not count) for this many seconds (REVIEW 2026-12-03 03:xx: against mate farming)
SK = ('flee', 'avoid', 'warm', 'trail', 'listen', 'seek')
MASK = dict(seek=slice(0, 3), flee=slice(3, 6), avoid=slice(6, 11), trail=slice(11, 13), listen=slice(16, 18), warm=slice(18, 20))
FILE = dict(seek='skill_seek_{}_cur', listen='skill_listen_{}_cur', flee='skill_flee_{}', avoid='skill_avoid_{}', trail='skill_trail_{}', warm='skill_warm_{}')


def load(seed):
    out = {}
    for k in SK: z = np.load(f"{HERE}/runs/{FILE[k].format(seed)}.npz"); out[k] = (S.Brain(int(z['H'])), z['theta'])
    return out


def spot(rng, pos, obs, dmin, dmax=RW):
    for _ in range(100_000):   # was `while True`: hung arbiter_v2 seed 1 for 35 h (LOG 2026-12-04 17:20) when the creature was out of reach of the world disc
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0, 1) ** 0.5 * RW; p = d * np.array([np.cos(a), np.sin(a)]); dd = np.hypot(*(p - pos))
        if dmin < dd < dmax and (not len(obs) or (np.hypot(obs[:, 0] - p[0], obs[:, 1] - p[1]) > obs[:, 2] + 1.5).all()): return p
    # fallback: no spot inside the world fits (the creature has wandered far off, or its position is not finite): place it dmin..dmax from the creature
    if not np.all(np.isfinite(pos)): pos = np.zeros(2)
    a, d = rng.uniform(0, 2 * np.pi), rng.uniform(dmin, max(dmin, min(dmax, dmin + 20))); return pos + d * np.array([np.cos(a), np.sin(a)])


def lay_trail(rng, pos, obs):
    p = spot(rng, pos, obs, 8, 30); h = rng.uniform(0, 2 * np.pi); k = 0.0; pts = [p.copy()]
    for i in range(80):
        k = 0.9 * k + rng.normal(0, 0.035); h += k; p = p + 0.5 * np.array([np.cos(h), np.sin(h)]); pts.append(p.copy())
    return np.array(pts)


def wanted(x, hunger, cold, have, warm_at=0.6):
    """Which skills the rules call for, in priority order (only skills the creature has)."""
    w = []
    if x[5] > 0.35: w.append('flee')
    if x[6:11].max() > 0.5: w.append('avoid')
    if cold > warm_at: w.append('warm')
    if x[11:13].max() > 0.15: w.append('trail')
    if hunger < 0.3 and x[16:18].max() > 0.02: w.append('listen')
    w.append('seek'); return [k for k in w if k in have]


def run(brains, seed, mode='switch', have=SK, body='dot', legs=None, n_legs=6, secs=60, record=False, warm_at=0.6, arb=None):
    """arb: a function (x, hunger, cold) -> skill name, used with mode='learned' (creature_arb.py)."""
    rng = np.random.default_rng(int(seed) + 51); steps = int(secs / DT); obs = co.field(rng, np.array([1e6, 1e6]), 30); pos, th, c = np.zeros(2), 0.0, 0.0
    food = np.array([spot(rng, pos, obs, 6) for _ in range(12)]); X = spot(rng, pos, obs, 20, 35); xh = rng.uniform(0, 2 * np.pi); chase = False
    mate = spot(rng, pos, obs, 20, 35); warm = spot(rng, pos, obs, 10, 30); pts = lay_trail(rng, pos, obs); phase = rng.uniform(0, 0.6)
    if body == 'legs':
        env = crawl.Crawler(n_legs); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env)
    ear, wslow, hunger, cold, u, ur = np.zeros(2), None, 0.0, 0.0, 0.0, 0.0; quiet = -1.0
    if mode == 'hub': arb.reset()
    n = dict(food=0, cache=0, mate=0, cold_s=0.0, caught=False, touch=0); use = {k: 0 for k in SK}; tr = []; t = 0
    for t in range(steps):
        x = np.zeros(S.NI); j = int(np.hypot(food[:, 0] - pos[0], food[:, 1] - pos[1]).argmin()); x[0:3] = S.look(pos, th, food[j]); x[3:6] = S.look(pos, th, X)
        x[6:11] = S.antennae(pos, th, obs); x[11:13] = S.smell(pos, th, pts)
        d = mate - pos; on = (((t * DT + phase) % 0.6) < 0.15) and t * DT >= quiet
        ear = np.maximum(ear * (1 - DT / 0.4), on / (1 + np.hypot(*d) / S.EARD) * (0.3 + 0.7 * np.maximum(0, np.cos(np.arctan2(d[1], d[0]) - th - S.EARS)))); x[16:18] = ear
        v = float(np.exp(-np.hypot(*(warm - pos)) / 15.0)); wslow = v if wslow is None else wslow + (v - wslow) * DT; x[18:20] = v, np.clip(10 * (v - wslow), -1, 1)
        hunger = min(1.0, hunger + DT / 20); cold = min(1.0, cold + DT / 40); active = []
        if mode in ('switch', 'blend', 'nomask', 'learned'):
            w = [arb(x, hunger, cold)] if mode == 'learned' else wanted(x, hunger, cold, have, warm_at); active = w if mode == 'blend' else w[:1]; us = []
            for k in active:
                b, thk = brains[k]; xi = x
                if mode != 'nomask': xi = np.zeros(S.NI); xi[MASK[k]] = x[MASK[k]]
                us.append(b.act(thk, xi)[0]); use[k] += 1 / len(active)
            u = float(np.mean(us)) if us else 0.0
        elif mode == 'hub':      # hub.py: every skill brain runs on its own senses every step; the hub turns all six commands and the drives into one command
            cmds = np.zeros(len(SK))
            for i, k in enumerate(SK):
                b, thk = brains[k]; xi = np.zeros(S.NI); xi[MASK[k]] = x[MASK[k]]; cmds[i] = b.act(thk, xi)[0]
            u = arb(x, hunger, cold, cmds); use[SK[int(np.argmin(np.abs(cmds - u)))]] += 1
        elif mode == 'random':
            if t % 50 == 0: ur = float(rng.uniform(-0.6, 0.6))
            u = ur
        else: u = 0.0
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; pos = pos + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); pos, th = env.pos, env.th
        pos, hit, _ = S.push(pos, obs); n['touch'] += hit
        if body == 'legs': env.pos = pos
        dd = np.hypot(food[:, 0] - pos[0], food[:, 1] - pos[1]); j = int(dd.argmin())
        if dd[j] < 1.5: n['food'] += 1; hunger = 0.0; food[j] = spot(rng, pos, obs, 6)
        if min(np.hypot(*(pts[0] - pos)), np.hypot(*(pts[-1] - pos))) < 2.0: n['cache'] += 1; hunger = 0.0; pts = lay_trail(rng, pos, obs)
        if np.hypot(*(mate - pos)) < 2.0 and t * DT >= quiet: n['mate'] += 1; mate = spot(rng, pos, obs, 20, 35); quiet = t * DT + REFRACT
        if np.hypot(*(warm - pos)) < 3.0: cold = 0.0
        if cold >= 1.0: n['cold_s'] += DT
        e = pos - X; dist = float(np.hypot(*e)); chase = dist < 12 or (chase and dist < 18)
        if chase: X = X + e / max(dist, 1e-9) * 3.5 * DT
        else:
            xh += rng.normal(0, 0.15); X = X + 1.5 * DT * np.array([np.cos(xh), np.sin(xh)])
            if np.hypot(*X) > RW: xh = np.arctan2(-X[1], -X[0])
        if record: tr.append((pos.copy(), th, u, (active or [mode])[0], food.copy(), X.copy(), mate.copy(), pts.copy(), hunger, cold, hit) + ((env.feet().copy(), env.grip().copy(), ctrl.phi.copy()) if body == 'legs' else ()))
        if np.hypot(*(pos - X)) < 1.5: n['caught'] = True; break
    alive = (t + 1) * DT; pts_ = n['food'] + 5 * n['cache'] + 3 * n['mate'] - 0.1 * n['cold_s']
    out = dict(points=pts_, alive_s=alive, use={k: v / (t + 1) for k, v in use.items()}, **n)
    if record: out.update(trace=tr, obs=obs, warm=warm, env=env if body == 'legs' else None)
    return out


def test(brains, seeds, **kw):
    r = [run(brains, s, **kw) for s in seeds]; pt = np.array([q['points'] for q in r])
    return dict(points=float(pt.mean()), sem=float(pt.std() / np.sqrt(len(pt))), food=float(np.mean([q['food'] for q in r])), cache=float(np.mean([q['cache'] for q in r])), mate=float(np.mean([q['mate'] for q in r])),
                cold_s=float(np.mean([q['cold_s'] for q in r])), caught=float(np.mean([q['caught'] for q in r])), alive_s=float(np.mean([q['alive_s'] for q in r])), touch=float(np.mean([q['touch'] / (q['alive_s'] / DT) for q in r])),
                use={k: float(np.mean([q['use'][k] for q in r])) for k in SK}, n=len(r))


def main2():
    """V=2 (REVIEW 2026-12-03 00:15): seek with one other skill at a time, and the warm rule firing earlier."""
    N = int(E('N', '30')); S0 = range(300_000, 300_000 + N); out = {}; t0 = time.time(); name = 'creature_v2'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    for cs in (1, 2, 3):
        B = load(cs); o = {f'seek_and_{k}': test(B, S0, have=(k, 'seek')) for k in SK[:-1]}
        o['switch_warm_at_0.4'] = test(B, S0, warm_at=0.4); o['switch_warm_at_0.8'] = test(B, S0, warm_at=0.8); o['seek_flee_avoid'] = test(B, S0, have=('flee', 'avoid', 'seek')); out[cs] = o
        for k, q in o.items(): print(f"creature {cs} {k:18s} points {q['points']:6.1f} +-{q['sem']:.1f}  food {q['food']:5.1f} cache {q['cache']:4.2f} mate {q['mate']:4.2f} cold {q['cold_s']:4.1f}s caught {q['caught']:4.0%} touching {q['touch']:4.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in q['use'].items()) + f"  {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(config=dict(n=N, secs=60), test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


def main():
    if E('V', '') == '2': return main2()
    N, tag = int(E('N', '40')), E('TAG', '_v1'); S0 = range(300_000, 300_000 + N); out = {}; t0 = time.time(); name = f'creature{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    for cs in (1, 2, 3):
        B = load(cs); o = {}; o['switch'] = test(B, S0); o['blend'] = test(B, S0, mode='blend'); o['switch_no_mask'] = test(B, S0, mode='nomask'); o['seek_alone'] = test(B, S0, have=('seek',))
        for k in SK[:-1]: o[f'without_{k}'] = test(B, S0, have=tuple(q for q in SK if q != k))
        if cs == 1: o['straight_walker'] = test(B, S0, mode='straight'); o['random_walker'] = test(B, S0, mode='random')
        for ls in (1, 2, 3): o[f'switch_legs{ls}'] = test(B, range(300_000, 300_010), body='legs', legs=np.load(f'{HERE}/runs/target_legg_6_{ls}.npz')['theta'])
        out[cs] = o
        for k, q in o.items(): print(f"creature {cs} {k:18s} points {q['points']:6.1f} +-{q['sem']:.1f}  food {q['food']:5.1f} cache {q['cache']:4.2f} mate {q['mate']:4.2f} cold {q['cold_s']:4.1f}s caught {q['caught']:4.0%} touching {q['touch']:4.0%}  " + ' '.join(f"{a}:{b:.0%}" for a, b in q['use'].items()) + f"  {time.time() - t0:.0f}s", flush=True)
    json.dump(dict(config=dict(n=N, secs=60), test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
