"""Crossed or uncrossed wiring between two brain halves (owner: "should we cross the wires like humans do?" ... "add it", LOG 2026-12-03).
  TASK=seek WIRE=cross SIGN=pos SEED=1 python crosswire.py
Two mirror-image halves with the same numbers. Unlike HEMI=1 in brain.py, each half is tied to a side:
  it senses only its own side: its eye on the target, its two antennae (70 and 25 degrees to its side), plus the two things on
  the midline (how near the target is, the centre antenna);  5 inputs -> 4 units -> one output in [0, 1] = a drive.
  WIRE=same   the left half drives the left legs, the right half the right legs (uncrossed)
  WIRE=cross  the left half drives the RIGHT legs and the right half the left legs (crossed, as in vertebrates)
The body turns towards the side whose legs are driven less: turn command = right drive - left drive.
  SIGN=free   connections may be positive or negative (then crossed and uncrossed can express the same things)
  SIGN=pos    every connection only excites (weights >= 0; the resting level of each unit is free). More sensed = more drive.
Tasks (worlds, senses and scores from skills.py): `seek` (a target 40 m away, eyes; front-first schedule) and `avoid` (45 obstacles, antennae).
Prediction written down before running: with SIGN=free no difference; with SIGN=pos crossed learns seek and uncrossed learns avoid.
COMM=1 (owner: "does it need a connection volume?", LOG 2026-12-03): a commissure. Each half's 4 units also hear the other half's 4 units from the
step before, through 16 more connections (the same on both sides, free in sign: across the midline the effect is often inhibiting). Files get _comm.
TASK=wall (LOG 2026-12-03 17:20): the pocket wall of maplobe.py between the start and a target 30 m away, met head-on; which end is short is random.
12 s episodes. Score = metres gained - 10 m per second touching. A mirror-symmetric brain with no memory of its own has no way to choose a side here.
29 numbers (45 with COMM). Env: TASK, WIRE, SIGN, COMM, SEED, GENS (100), POP (64), K (4). Outputs runs/cross_<task>_<wire>_<sign>_<seed>.npz, results/cross_....json.
Tests: dot (100 worlds), a straight walker, and the same brain on leg set 1 (30 worlds)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl, skills as S, maplobe as ML
from brain import CMD, YAW, SPD, TAU
from crawl_target import LegGain
E = os.environ.get
COMM = int(E('COMM', '0'))
CK = E('CK', 'delay')   # REVIEW 2026-12-03 23:45 ablations of the link: delay (as first run), now (no delay: each half hears the other's units of the same step), inhib (with delay, link weights can only inhibit)
DT, NP_ = crawl.DT, 5 * 4 + 4 + 4 + 1 + 16 * COMM
LEFT, RIGHT = [0, 2, 6, 7, 8], [1, 2, 10, 9, 8]          # own eye, target nearness, own antenna at 70 deg, own antenna at 25 deg, centre antenna


def half(theta, x, pos, other=None):
    """-> (drive, this half's units). other = the other half's units from the step before (commissure)."""
    W1, b1, w2, b2 = theta[:20].reshape(4, 5), theta[20:24], theta[24:28], theta[28]
    if pos: W1, w2 = np.abs(W1), np.abs(w2)
    L = theta[29:45].reshape(4, 4)
    if CK == 'inhib': L = -np.abs(L)
    h = np.tanh(W1 @ x + b1 + (L @ other if other is not None else 0)); return 1 / (1 + np.exp(-(w2 @ h + b2))), h


def command(theta, x, wire, pos, st=None):
    """st = [left units, right units] from the step before, updated in place when the commissure is on."""
    (dl, hl), (dr, hr) = half(theta, x[LEFT], pos, st[1] if st else None), half(theta, x[RIGHT], pos, st[0] if st else None)
    if st and CK == 'now':      # settle within the step: two more passes, each half hearing the other's units of this step
        for _ in range(2): (dl, hl), (dr, hr) = half(theta, x[LEFT], pos, hr), half(theta, x[RIGHT], pos, hl)
    if st: st[0], st[1] = hl, hr
    if wire == 'cross': dl, dr = dr, dl
    return float(np.clip(dr - dl, -1, 1))


def run(theta, task, seed, wire, pos, body='dot', legs=None, steps=300, cone=np.pi, policy='brain'):
    rng = np.random.default_rng(int(seed) + 13); th0 = 0.0
    if body == 'legs':
        env = crawl.Crawler(6); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env); th0 = float(env.th)
    w = S.make_world('seek' if task == 'wall' else task, rng, th0, cone)
    if task == 'wall': G, obs, w['short'] = ML.world(rng); w['T'], w['obs'] = G, obs; steps = 600
    p, th, c = np.zeros(2), th0, 0.0; st = [np.zeros(4), np.zeros(4)] if COMM else None
    for t in range(steps):
        u = command(theta, S.sense(w, p, th), wire, pos, st) if policy == 'brain' else 0.0
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; p = p + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); p, th = env.pos, env.th
        p, hit, cdir = S.push(p, w['obs'])
        if body == 'legs': env.pos = p
        S.update(w, p, hit, th, cdir)
    if task == 'wall': d = float(np.hypot(*(w['T'] - p))); return dict(score=30.0 - d - 10.0 * w['band'] * DT, touch=w['band'] / w['n'], reached=d < 3.0, short=w['short'])
    return dict(score=float(S.score(w, p, steps)), touch=w['band'] / w['n'])


def test(theta, task, wire, pos, seeds=range(200_000, 200_100), **kw):
    r = [run(theta, task, s, wire, pos, **kw) for s in seeds]; sc = np.array([q['score'] for q in r]); return dict(score=float(sc.mean()), sem=float(sc.std() / np.sqrt(len(sc))), touch=float(np.mean([q['touch'] for q in r])), n=len(r), **(dict(reached=float(np.mean([q['reached'] for q in r])), reached_short_left=float(np.mean([q['reached'] for q in r if q['short'] > 0])), reached_short_right=float(np.mean([q['reached'] for q in r if q['short'] < 0]))) if 'reached' in r[0] else {}))


def main():
    task, wire, sign, seed, gens, pop, K = E('TASK', 'seek'), E('WIRE', 'cross'), E('SIGN', 'pos'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64')), int(E('K', '4'))
    name = f"cross_{task}_{wire}_{sign}_{seed}{'_comm' if COMM else ''}{'_' + CK if COMM and CK != 'delay' else ''}"; pos = sign == 'pos'; sigma, lr = 0.1, 0.05
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    rng = np.random.default_rng(seed + 2700 + 7 * (task == 'avoid')); theta = np.concatenate([rng.standard_normal(20) * 0.5, np.zeros(4), rng.standard_normal(4) * 0.5, [0.0], np.zeros(16 * COMM)]); n = NP_
    cfg = dict(ck=CK, comm=COMM, task=task, wire=wire, sign=sign, seed=seed, gens=gens, pop=pop, K=K, nparams=n); print(json.dumps(cfg), flush=True)
    cone_of = lambda g: np.deg2rad(min(180.0, 45 + 135 * g / (0.6 * gens))); m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, task, wire, pos, seeds=range(100_000, 100_020)); hist.append(dict(gen=gen, **s)); print(f"gen {gen:4d}  {task} {wire} {sign}: score {s['score']:6.2f}  touching {s['touch']:4.0%}  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([run(th, task, gseed + j, wire, pos, cone=cone_of(gen))['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, task=task, wire=wire, sign=sign)
    legs = np.load(f'{HERE}/runs/target_legg_6_1.npz')['theta']
    out = dict(dot=test(theta, task, wire, pos), straight=test(theta, task, wire, pos, policy='straight'), legs1=test(theta, task, wire, pos, seeds=range(200_000, 200_030), body='legs', legs=legs))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    if task == 'wall': print(f"wall: reached the target in {out['dot']['reached']:.0%} of worlds (short end left {out['dot']['reached_short_left']:.0%}, right {out['dot']['reached_short_right']:.0%}); legs {out['legs1']['reached']:.0%}", flush=True)
    print(f"--- {name}: dot {out['dot']['score']:.1f} (touching {out['dot']['touch']:.0%}); straight walker {out['straight']['score']:.1f} ({out['straight']['touch']:.0%}); legs {out['legs1']['score']:.1f} ({out['legs1']['touch']:.0%}); {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
