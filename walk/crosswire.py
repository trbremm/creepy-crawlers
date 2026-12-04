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
CK = E('CK', 'delay')
FAT = int(E('FAT', '0'))
FATP, FATFIX = float(E('FATP', '-6')), int(E('FATFIX', '0'))
DA, DAK = int(E('DA', '0')), float(E('DAK', '2'))   # LOG 2026-12-04 22:40 (owner: dopamine to counter tiring and give focus): a global signal m = clip(k * (progress - its running mean), 0, 1);
# progress = approach speed to the target / 3 m/s, running mean over 2 s (so m is surprise, a reward prediction error); tiring rate becomes u * (1 - m). k = exp(theta[IK]), evolved, starts at DAK   # LOG 2026-12-04 22:00: start value of p (u = exp p) and 1 = keep u, tau fixed (not evolved)   # REVIEW 2026-12-04 15:10 #4 (owner: tiring units): each half's units carry a resource r (starts 1): r += DT*((1-r)/tau - u*r*|h|);
# a unit passes on h*r (to its drive and across the link). u = exp(p), tau = exp(q): two shared numbers appended to theta, p from -6 (u ~ 0.0025, ~off), q from log(1 s)   # REVIEW 2026-12-03 23:45 ablations of the link: delay (as first run), now (no delay: each half hears the other's units of the same step), inhib (with delay, link weights can only inhibit)
DT, NP_ = crawl.DT, 5 * 4 + 4 + 4 + 1 + 16 * COMM + 2 * FAT + DA
NB = 29 + 16 * COMM; IP, IQ, IK = NB, NB + 1, NB + 2      # where the tiring (p, q) and dopamine (log k) numbers sit in theta
LEFT, RIGHT = [0, 2, 6, 7, 8], [1, 2, 10, 9, 8]          # own eye, target nearness, own antenna at 70 deg, own antenna at 25 deg, centre antenna


def half(theta, x, pos, other=None, r=None):
    """-> (drive, this half's units h, what it passes on a = h*r). other = what the other half passed on the step before (commissure)."""
    W1, b1, w2, b2 = theta[:20].reshape(4, 5), theta[20:24], theta[24:28], theta[28]
    if pos: W1, w2 = np.abs(W1), np.abs(w2)
    L = theta[29:45].reshape(4, 4)
    if CK == 'inhib': L = -np.abs(L)
    h = np.tanh(W1 @ x + b1 + (L @ other if other is not None else 0)); a = h * r if r is not None else h; return 1 / (1 + np.exp(-(w2 @ a + b2))), h, a


def command(theta, x, wire, pos, st=None):
    """st = [left passed-on, right passed-on(, left r, right r with FAT)] from the step before, updated in place when the commissure is on."""
    rl, rr = (st[2], st[3]) if st and FAT else (None, None)
    (dl, hl, al), (dr, hr, ar) = half(theta, x[LEFT], pos, st[1] if st else None, rl), half(theta, x[RIGHT], pos, st[0] if st else None, rr)
    if st and CK == 'now':      # settle within the step: two more passes, each half hearing the other's units of this step
        for _ in range(2): (dl, hl, al), (dr, hr, ar) = half(theta, x[LEFT], pos, ar, rl), half(theta, x[RIGHT], pos, al, rr)
    if st:
        st[0], st[1] = al, ar
        if FAT: u, tau = np.exp(theta[IP]) * (1 - (st[4] if DA else 0.0)), np.exp(theta[IQ]); st[2] = np.clip(rl + DT * ((1 - rl) / tau - u * rl * np.abs(hl)), 0, 1); st[3] = np.clip(rr + DT * ((1 - rr) / tau - u * rr * np.abs(hr)), 0, 1)
    if wire == 'cross': dl, dr = dr, dl
    return float(np.clip(dr - dl, -1, 1))


def run(theta, task, seed, wire, pos, body='dot', legs=None, steps=300, cone=np.pi, policy='brain'):
    rng = np.random.default_rng(int(seed) + 13); th0 = 0.0
    if body == 'legs':
        env = crawl.Crawler(6); leg, bd = env.reset(int(seed)); ctrl = LegGain(); ctrl.reset(legs, np.random.default_rng(int(seed) + 1), env); th0 = float(env.th)
    w = S.make_world('seek' if task == 'wall' else task, rng, th0, cone)
    if task == 'wall': G, obs, w['short'] = ML.world(rng); w['T'], w['obs'] = G, obs; steps = 600
    p, th, c = np.zeros(2), th0, 0.0; st = ([np.zeros(4), np.zeros(4)] + ([np.ones(4), np.ones(4)] if FAT else []) + ([0.0] if DA else [])) if COMM else None
    dprev, pbar, msum = None, 0.0, 0.0
    touched, sides, rmin = False, set(), 1.0
    for t in range(steps):
        if DA and st is not None and w['T'] is not None:   # dopamine: surprise in progress toward the target
            d = float(np.hypot(*(w['T'] - p))); prog = 0.0 if dprev is None else (dprev - d) / DT / 3.0; dprev = d
            st[4] = float(np.clip(np.exp(theta[IK]) * (prog - pbar), 0, 1)); pbar += DT / 2.0 * (prog - pbar); msum += st[4]
        u = command(theta, S.sense(w, p, th), wire, pos, st) if policy == 'brain' else 0.0
        if body == 'dot':
            c += (u - c) * DT / TAU; ac = abs(c); th += np.sign(c) * np.interp(ac, CMD, YAW) * DT; p = p + np.interp(ac, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        else:
            leg, bd, info = env.step(ctrl.act(leg, bd, u)); p, th = env.pos, env.th
        p, hit, cdir = S.push(p, w['obs'])
        if body == 'legs': env.pos = p
        S.update(w, p, hit, th, cdir)
        if task == 'wall':   # commits to one side: after first coming within 3 m of the wall, the body never changes side of the start-target line (|offset| > 0.5 m)
            touched = touched or bool((np.hypot(w['obs'][:, 0] - p[0], w['obs'][:, 1] - p[1]) - w['obs'][:, 2]).min() < 3.0); g = w['T'] / np.linalg.norm(w['T']); lat = g[0] * p[1] - g[1] * p[0]
            if touched and abs(lat) > 0.5: sides.add(lat > 0)
            if st and FAT: rmin = min(rmin, float(min(st[2].min(), st[3].min())))
    if task == 'wall': d = float(np.hypot(*(w['T'] - p))); return dict(score=30.0 - d - 10.0 * w['band'] * DT, touch=w['band'] / w['n'], reached=d < 3.0, short=w['short'], commit=(len(sides) <= 1) if touched else None, rmin=rmin, dopamine=msum / steps)
    return dict(score=float(S.score(w, p, steps)), touch=w['band'] / w['n'])


def test(theta, task, wire, pos, seeds=range(200_000, 200_100), **kw):
    r = [run(theta, task, s, wire, pos, **kw) for s in seeds]; sc = np.array([q['score'] for q in r]); return dict(score=float(sc.mean()), sem=float(sc.std() / np.sqrt(len(sc))), touch=float(np.mean([q['touch'] for q in r])), n=len(r), **(dict(reached=float(np.mean([q['reached'] for q in r])), reached_short_left=float(np.mean([q['reached'] for q in r if q['short'] > 0])), reached_short_right=float(np.mean([q['reached'] for q in r if q['short'] < 0])), commit=float(np.mean([q['commit'] for q in r if q['commit'] is not None])) if any(q['commit'] is not None for q in r) else float('nan'), touched_share=float(np.mean([q['commit'] is not None for q in r])), rmin=float(np.mean([q['rmin'] for q in r])), dopamine=float(np.mean([q['dopamine'] for q in r]))) if 'reached' in r[0] else {}))


def main():
    task, wire, sign, seed, gens, pop, K = E('TASK', 'seek'), E('WIRE', 'cross'), E('SIGN', 'pos'), int(E('SEED', '1')), int(E('GENS', '100')), int(E('POP', '64')), int(E('K', '4'))
    name = f"cross_{task}_{wire}_{sign}_{seed}{'_comm' if COMM else ''}{'_' + CK if COMM and CK != 'delay' else ''}{'_fat' if FAT else ''}" + E('TAG', ''); pos = sign == 'pos'; sigma, lr = 0.1, 0.05
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    rng = np.random.default_rng(seed + 2700 + 7 * (task == 'avoid')); theta = np.concatenate([rng.standard_normal(20) * 0.5, np.zeros(4), rng.standard_normal(4) * 0.5, [0.0], np.zeros(16 * COMM)]); n = NP_
    if E('INIT', ''): theta = np.load(f"{HERE}/{E('INIT')}")['theta'][:29 + 16 * COMM].astype(float).copy()   # fine-tune from a trained brain (LOG 2026-12-04 20:20)
    if FAT: theta = np.concatenate([theta, [FATP, 0.0]])
    if DA: theta = np.concatenate([theta, [np.log(DAK)]])
    theta0 = theta.copy()
    cfg = dict(da=DA, dak=DAK, fatp=FATP, fatfix=FATFIX, fat=FAT, init=E('INIT', ''), ck=CK, comm=COMM, task=task, wire=wire, sign=sign, seed=seed, gens=gens, pop=pop, K=K, nparams=n); print(json.dumps(cfg), flush=True)
    cone_of = lambda g: np.deg2rad(min(180.0, 45 + 135 * g / (0.6 * gens))); m, v, b1, b2, hist, t0 = np.zeros(n), np.zeros(n), 0.9, 0.999, [], time.time()
    for gen in range(gens + 1):
        if gen % 10 == 0:
            s = test(theta, task, wire, pos, seeds=range(100_000, 100_020)); hist.append(dict(gen=gen, **s, **(dict(u=float(np.exp(theta[IP])), tau=float(np.exp(theta[IQ]))) if FAT else {}), **(dict(k=float(np.exp(theta[IK]))) if DA else {}))); print(f"gen {gen:4d}  {task} {wire} {sign}: score {s['score']:6.2f}  touching {s['touch']:4.0%}" + (f"  reached {s['reached']:.0%} commit {s['commit']:.0%}" if 'reached' in s else '') + (f"  u {np.exp(theta[IP]):.4f} tau {np.exp(theta[IQ]):.2f}s" if FAT else '') + (f"  k {np.exp(theta[IK]):.2f}" if DA else '') + f"  {time.time() - t0:5.0f}s", flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, n)); gseed = seed * 1_000_000 + gen * 10
        if FAT and FATFIX: eps[:, IP:IQ + 1] = 0.0
        cand = np.concatenate([theta + sigma * eps, theta - sigma * eps])
        F = np.array([np.mean([run(th, task, gseed + j, wire, pos, cone=cone_of(gen))['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (m / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, task=task, wire=wire, sign=sign)
    legs = np.load(f'{HERE}/runs/target_legg_6_1.npz')['theta']
    out = dict(start=test(theta0, task, wire, pos), dot=test(theta, task, wire, pos), straight=test(theta, task, wire, pos, policy='straight'), legs1=test(theta, task, wire, pos, seeds=range(200_000, 200_030), body='legs', legs=legs))
    if FAT: out['learned_u'], out['learned_tau_s'] = float(np.exp(theta[IP])), float(np.exp(theta[IQ]))
    if DA: out['learned_k'] = float(np.exp(theta[IK]))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    if task == 'wall': print(f"start: reached {out['start']['reached']:.0%} commit {out['start']['commit']:.0%}; now: commit {out['dot']['commit']:.0%}" + (f"; u {out['learned_u']:.4f} tau {out['learned_tau_s']:.2f}s" if FAT else ''), flush=True); print(f"wall: reached the target in {out['dot']['reached']:.0%} of worlds (short end left {out['dot']['reached_short_left']:.0%}, right {out['dot']['reached_short_right']:.0%}); legs {out['legs1']['reached']:.0%}", flush=True)
    print(f"--- {name}: dot {out['dot']['score']:.1f} (touching {out['dot']['touch']:.0%}); straight walker {out['straight']['score']:.1f} ({out['straight']['touch']:.0%}); legs {out['legs1']['score']:.1f} ({out['legs1']['touch']:.0%}); {time.time() - t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
