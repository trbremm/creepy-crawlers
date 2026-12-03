"""One-sidedness check for every trained skill and navigating brain (Stage 0 of the tentacle plan; LOG 2026-12-03).
  python sidecheck.py            -> results/sidecheck.json, table on stdout
Main found (LOG 2026-12-03 14:24) that every navigating brain dodges round a wall on one side only. This asks the same of all parts,
with no training, on the dot body:
  - Each test world is run as it is AND as its mirror image (every thing in it reflected left <-> right about the start heading).
    A left-right symmetric brain gives exactly the mirrored path, so any difference between the pair comes from the brain.
  - side gap: mean score with the thing starting on the creature's LEFT minus with it on the RIGHT (each pair gives one of each),
    +- standard error of the paired difference. Only for skills with one thing at a bearing (seek, flee, orbit, hug, trail,
    listen, warm, climb, contour, navigate).
  - drift: mean heading change (deg) over a pair, (dth(world) + dth(mirror)) / 2. Exactly 0 for a symmetric brain; >0 = turns left.
  - pair diff: mean |score(world) - score(mirror)| (all skills).
  - policy asymmetry: on the states visited, mean |u(x) + u(mirror x)| / mean |u(x)|: 0 = symmetric, 1 = the mirrored situation gets no
    mirrored answer at all, up to 2 = the opposite answer.
  - For orbit and hug: share of pairs where the creature goes round the same way (clockwise or not) in both worlds = handedness.
Controls: navigate brains (brain.py, known one-sided) and the same brains made symmetric (HEMI formula, must give 0 everywhere)."""
import os, sys, json
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import skills as sk, brain as bm, crawl_obst as co
from brain import CMD, YAW, SPD, TAU
DT = sk.DT
# skills.py senses: eyes T(L,R,near) 0-2, danger 3-5, antennae 6-10 (L..R), smell 11-12, touch 13-15 (L,F,R), ears 16-17, warmth 18-19, gravity 20 pitch 21 roll
SMIR = [1, 0, 2, 4, 3, 5, 10, 9, 8, 7, 6, 12, 11, 15, 14, 13, 17, 16, 18, 19, 20, 21]
SSGN = np.ones(22); SSGN[21] = -1.0
N = int(os.environ.get('N', '100'))
SEEDS = range(200_000, 200_000 + N)


def mirror_world(w):
    f = lambda a: None if a is None else a * np.array([1.0, -1.0] + [1.0] * (np.shape(a)[-1] - 2))
    for k in ('T', 'X', 'S', 'Wm'): w[k] = f(w[k])
    if len(w['obs']): w['obs'] = f(w['obs'])
    if w['pts'] is not None: w['pts'] = f(w['pts'])
    if w['hill'] is not None: w['hill'] = f(w['hill'])
    return w


def side_of(w):
    for k in ('T', 'X', 'S', 'Wm'):
        if w[k] is not None: return np.sign(w[k][1])
    if w['skill'] in ('hug',): return np.sign(w['obs'][0, 1])
    if w['hill'] is not None: return np.sign(w['hill'][1])
    if w['pts'] is not None: return np.sign(w['pts'][15, 1])       # where the trail heads in its first 7 m
    return 0.0


def run_skill(br, theta, skill, seed, mirror):
    """skills.run on the dot, with the world optionally mirrored. Returns score, heading change, side, sense/command pairs, orbit sign."""
    rng = np.random.default_rng(int(seed) + 13); w = sk.make_world(skill, rng, 0.0)
    if mirror: w = mirror_world(w)
    side = side_of(w); pos, th, c = np.zeros(2), 0.0, 0.0; xs, us = [], []; ang0 = None; wind = 0.0
    C = w['T'] if skill == 'orbit' else (w['obs'][0, :2] if skill == 'hug' else None)
    for t in range(sk.STEPS if hasattr(sk, 'STEPS') else 300):
        x = sk.sense(w, pos, th); u, cl = br.act(theta, x); g = sk.grad(w['hill'], pos)
        if t % 5 == 0: xs.append(x); us.append(u)
        c += (u - c) * DT / TAU; ac = abs(c); f = np.interp(cl, sk.CLAWC, sk.CLAWF); th += np.sign(c) * np.interp(ac, CMD, YAW) * f * DT
        pos = pos + (np.interp(ac, CMD, SPD) * f * np.array([np.cos(th), np.sin(th)]) - np.interp(cl, sk.CLAWC, sk.CLAWK) * g) * DT
        pos, hit, cdir = sk.push(pos, w['obs'])
        if C is not None:
            a = float(np.arctan2(*(pos - C)[::-1]))
            if ang0 is not None: wind += sk.wrap(a - ang0)
            ang0 = a
        if sk.update(w, pos, hit, th, cdir): break
    return dict(score=float(sk.score(w, pos, 300)), dth=float(th), side=float(side), xs=np.array(xs), us=np.array(us), wind=wind)


def run_nav(br, theta, seed, bearing, mirror, hemi=False):
    b = -bearing if mirror else bearing; T = 40.0 * np.array([np.cos(b), np.sin(b)])
    obs = co.field(np.random.default_rng(int(seed) + 2), np.array([40 * np.cos(bearing), 40 * np.sin(bearing)]), 30)
    if mirror: obs = obs * np.array([1.0, -1.0, 1.0])
    pos, th, c, xs, us, touch = np.zeros(2), 0.0, 0.0, [], [], 0
    for t in range(300):
        x = bm.senses(pos, th, T, obs); u = br.act(theta, x, hemi=hemi)
        if t % 5 == 0: xs.append(x); us.append(u)
        c += (u - c) * DT / TAU; a = abs(c); th += np.sign(c) * np.interp(a, CMD, YAW) * DT; pos = pos + np.interp(a, CMD, SPD) * DT * np.array([np.cos(th), np.sin(th)])
        pos, hit = bm.push_out(pos, obs); touch += hit
    return dict(score=float(40 - np.hypot(*(T - pos))), dth=float(th), side=float(np.sign(b)) if abs(np.sin(b)) > 1e-6 else 0.0, xs=np.array(xs), us=np.array(us), wind=0.0, touch=touch / 300)


def policy_asym(act, xs, us, mir, sgn):
    um = np.array([act(x[mir] * sgn) for x in xs]); return float(np.mean(np.abs(us + um)) / max(np.mean(np.abs(us)), 1e-9))


def summarise(pairs, act, mir, sgn):
    a = np.array([p[0]['score'] for p in pairs]); b = np.array([p[1]['score'] for p in pairs]); s = np.array([p[0]['side'] for p in pairs])
    out = dict(score=float((a.mean() + b.mean()) / 2), pair_diff=float(np.mean(np.abs(a - b))),
               drift_deg=float(np.rad2deg(np.mean([(p[0]['dth'] + p[1]['dth']) / 2 for p in pairs]))))
    m = s != 0
    if m.sum() >= 5:
        L = np.where(s[m] > 0, a[m], b[m]); R = np.where(s[m] > 0, b[m], a[m]); d = L - R
        out.update(left=float(L.mean()), right=float(R.mean()), gap=float(d.mean()), gap_sem=float(d.std() / np.sqrt(len(d))), n_side=int(m.sum()))
    xs = np.concatenate([p[k]['xs'] for p in pairs for k in (0, 1)]); us = np.concatenate([p[k]['us'] for p in pairs for k in (0, 1)])
    out['policy_asym'] = policy_asym(act, xs, us, mir, sgn)
    if any(p[0]['wind'] for p in pairs):
        same = [np.sign(p[0]['wind']) == np.sign(p[1]['wind']) for p in pairs if abs(p[0]['wind']) > 0.5 and abs(p[1]['wind']) > 0.5]
        ccw = [np.sign(p[k]['wind']) > 0 for p in pairs for k in (0, 1) if abs(p[k]['wind']) > 0.5]
        out.update(same_way=float(np.mean(same)) if same else None, ccw_share=float(np.mean(ccw)) if ccw else None, n_round=len(same))
    return out


def job(spec):
    kind, name, f = spec
    th = np.load(os.path.join(HERE, f))['theta']
    if kind == 'skill':
        br = sk.Brain(); skill = name
        pairs = [(run_skill(br, th, skill, s, False), run_skill(br, th, skill, s, True)) for s in SEEDS]
        r = summarise(pairs, lambda x: br.act(th, x)[0], SMIR, SSGN)
    else:
        br = bm.Brain(); hemi = kind == 'nav_hemi'
        bears = np.deg2rad([-60.0, -30.0, 30.0, 60.0]); per = max(N // 4, 5)
        pairs = [(run_nav(br, th, s, b, False, hemi), run_nav(br, th, s, b, True, hemi)) for b in bears for s in range(200_000, 200_000 + per)]
        r = summarise(pairs, lambda x: br.act(th, x, hemi=hemi), bm.MIRROR, np.ones(5))
        r['touch'] = float(np.mean([p[k]['touch'] for p in pairs for k in (0, 1)]))
    r.update(kind=kind, name=name, file=f); print(f"{kind:9s} {name:8s} {f:32s} score {r['score']:6.1f}  gap {r.get('gap', float('nan')):+6.1f}  drift {r['drift_deg']:+7.1f}  pairdiff {r['pair_diff']:5.1f}  pol {r['policy_asym']:.2f}", flush=True)
    return r


def specs():
    out = []
    cur = {'seek': '_cur', 'listen': '_cur'}
    for k in ('seek', 'avoid', 'flee', 'orbit', 'hug', 'trail', 'listen', 'warm', 'climb', 'contour', 'bump'):
        for s in (1, 2, 3):
            f = f'runs/skill_{k}_{s}{cur.get(k, "")}.npz'
            if os.path.exists(os.path.join(HERE, f)): out.append(('skill', k, f))
    for s in (1, 2, 3):
        out.append(('nav', 'navigate', f'runs/brain_{s}.npz')); out.append(('nav_hemi', 'navigate', f'runs/brain_{s}.npz'))
    return out


if __name__ == '__main__':
    with Pool(int(os.environ.get('NPROC', '4'))) as p: res = p.map(job, specs(), chunksize=1)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    with open(os.path.join(HERE, 'results', 'sidecheck.json'), 'w') as fh: json.dump(dict(n_worlds=N, results=res), fh, indent=1)
