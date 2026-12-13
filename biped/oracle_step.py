"""A first forward step in 3-D with perfect knowledge (bounded probe; mechanics before senses).

The upright support scaffold (growth_support.Support: ideal COM relative to each foot, load servo, pelvis
levelling) with frozen toddler-schooled gains does shift-lift-lower already. Here the lifted foot is carried
FORWARD before it is put down, then the weight goes back to both feet; the sagittal law (COM over the
load-weighted mid-foot) is what moves the body forward over the new base. Time in body units T:
  2-6 shift onto the stance foot; 8-9 lift; 9-11 swing the hip forward by `hip` rad (knee unchanged);
  11-12.5 lower: knee straightens, ankle keeps the sole level; 13-17 weight back to both feet; end 24.
Scores: survived, both soles in contact at the end, step length (swing minus stance foot, forward, in hip
heights L), COM forward of the stance foot at the end (in L).

    python -B biped/oracle_step.py --out biped/results/oracle/step.json
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from growth_support import Support, perturb, sole_low  # noqa: E402
from human_walk import other  # noqa: E402
from spatial_body import SpatialBody  # noqa: E402

R = Path(__file__).with_name('results')


def smooth(x):
    x = min(1., max(0., x))
    return x * x * (3 - 2 * x)


def step_episode(g, p, seed, side, hip=0.2, kick=3.0, back=True, want_mid=False):
    body = SpatialBody(morphology='human', growth=g)
    ctl = Support(body, p)
    perturb(body, ctl.L, seed, side, kick)
    support = other(side)
    T, dt = ctl.T, ctl.dt
    m, d = body.model, body.data
    foot = {s: m.body(f'{s}_foot').id for s in ('left', 'right')}
    fallen_at, clear = None, -1.
    x0 = {k: float(d.xpos[v][0]) for k, v in foot.items()}
    c0 = float(d.subtree_com[1][0])
    for i in range(int(24 * T / dt)):
        tT = i * dt / T
        if body.fallen():
            fallen_at = tT
            break
        if tT < 13:
            frac = smooth((tT - 2) / 4)
        else:
            frac = 1 - .5 * smooth((tT - 13) / 4) if back else 1.
        up = min(1., max(0., tT - 8)) * (1 - smooth((tT - 11) / 1.5))   # lift then lower
        fwd = smooth((tT - 9) / 2)                                       # hip forward, kept after landing
        hp = .3 * up + hip * fwd
        kn = -.6 * up
        extra = {f'{side}_hip_pitch': hp, f'{side}_knee': kn, f'{side}_ankle_pitch': -(hp + kn)}  # sole level: ankle undoes hip + knee
        if 9 <= tT < 12:
            clear = max(clear, sole_low(body, side))
        if want_mid and tT >= 12.5:  # the WANT: weight between the feet (sagittal target = equal-weighted mid-feet)
            w = smooth((tT - 12.5) / 4)
            for s_ in ctl.share:
                ctl.share[s_] = (1 - w) * ctl.share[s_] + w * .5
        body.drive(ctl(frac, support, extra))
        body.step()
    ok = fallen_at is None
    L = ctl.L
    step = float((d.xpos[foot[side]][0] - x0[side]) - (d.xpos[foot[support]][0] - x0[support])) / L
    com = float((d.subtree_com[1][0] - c0) - (d.xpos[foot[support]][0] - x0[support])) / L  # COM forward over the stance foot, since start
    both = bool(ok and all(body.contacts().values()))
    return {'g': g, 'seed': seed, 'side': side, 'hip': hip, 'survived_T': 24. if ok else round(fallen_at, 3),
            'both_down': both, 'step_L': round(step, 3), 'com_ahead_L': round(com, 3), 'clear_L': round(clear / L, 3),
            'stepped': bool(both and step >= .1), 'moved_onto': bool(both and step >= .1 and com >= .4 * step)}


WANT = False


def job(a):
    g, gs, hip, seed = a
    p = json.loads((R / f'growth_toddler_s{gs}.json').read_text())['params']
    r = step_episode(g, p, seed, 'right', hip, want_mid=WANT)
    r['want_mid'] = WANT
    r['gains'] = gs
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--hips', type=float, nargs='+', default=[0.0, 0.15, 0.3, 0.45])
    ap.add_argument('--sizes', type=float, nargs='+', default=[0.0, 1.0])
    ap.add_argument('--gains', type=int, nargs='+', default=[1, 2, 3])
    ap.add_argument('--starts', type=int, default=8)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--want_mid', action='store_true', help='after touchdown, want the weight between the feet')
    a = ap.parse_args()
    global WANT
    WANT = a.want_mid
    jobs = [(g, gs, h, 900000 + k) for g in a.sizes for gs in a.gains for h in a.hips for k in range(a.starts)]
    rows = []
    with ProcessPoolExecutor(a.workers) as pool:
        for r in pool.map(job, jobs):
            rows.append(r)
    out = {}
    for r in rows:
        key = f"g{r['g']} gains{r['gains']} hip{r['hip']}"
        o = out.setdefault(key, {'n': 0, 'stepped': 0, 'moved_onto': 0, 'both_down': 0, 'step_L': [], 'com_ahead_L': []})
        o['moved_onto'] += r['moved_onto']
        o['n'] += 1
        o['stepped'] += r['stepped']
        o['both_down'] += r['both_down']
        o['step_L'].append(r['step_L'])
        o['com_ahead_L'].append(r['com_ahead_L'])
    for k, o in out.items():
        print(k, 'stepped', o['stepped'], 'moved onto', o['moved_onto'], '/', o['n'], 'both down', o['both_down'], 'median step', np.median(o['step_L']),
              'median COM ahead', np.median(o['com_ahead_L']), flush=True)
    with a.out.open('x') as fh:
        json.dump({'summary': {k: {kk: (vv if not isinstance(vv, list) else float(np.median(vv))) for kk, vv in o.items()} for k, o in out.items()}, 'rows': rows}, fh, indent=1)


if __name__ == '__main__':
    main()
