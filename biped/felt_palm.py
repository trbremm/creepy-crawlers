"""Can the kneeling toddler FEEL the drift that the oracle fed back? (follows biped/oracle_palm.py)

Same clock (Codex's best: .2 graded ease, +6 roll, early third stiffness), same feedback law and direction,
same 6.5 s onset with 0.4 s fade-in. Only the signal changes:
  oracle  true sideways COM offset (simulator), the control;
  share   (planted - lifting side) touch load, palm + knee zones, in body weights;
  knees   the same, knee zones only;
  cop     touch-weighted sideways position of the touch zones in the pelvis frame (zone positions from the
          body's own joint angles) minus their unweighted centre: a felt pressure centre.
'Planted' is the first attempt's planted side throughout (the oracle's frame). Each signal's reference is its
own trajectory in start 6741; its gain is the oracle's (Kp per metre) times the slope dc/dsignal fitted on
6741's hold, times a scale. No simulator COM reaches the felt arms.

    python -B biped/felt_palm.py track --seeds 6741 6743 6747 --out track.json
    python -B biped/felt_palm.py screen --seeds 6741 6743 6747 --out dev.jsonl
    python -B biped/felt_palm.py test --signal cop --scale 1 --seeds 6811 6813 6817 --out test.jsonl
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from oracle_palm import shift_vector  # noqa: E402
from toddler_pair import Trial, REFERENCE, alternating_pair  # noqa: E402
from toddler_support import score  # noqa: E402
from toddler_touch import SupportTouch, SIDES  # noqa: E402

THIRD = 4000
SIGNALS = ('oracle', 'share', 'knees', 'cop')
ZONES = ('palm', 'thigh_wide', 'shin_wide')
KP_ORACLE = 30.0  # per metre, the oracle's frozen gain


def run(seed, flip, signal='oracle', kp=0., ref=None, record=False, onset=6.5, tau=0.0, u_const=None, ecopy=0.0, kernel=None, ki=0.0):
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14., touch=True)
    m = trial.b.model
    x, targets = alternating_pair()
    lift = "right" if flip else "left"
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    sv = shift_vector(trial, x, flip)
    sign = 1 if flip else -1  # world +y is left; 'toward planted' (first attempt) is -y unless flipped
    pel = m.body('pelvis').id
    touch = SupportTouch(m)
    sites = {f'{s}_{z}': m.site(f'touch_zone_{s}_{z}').id for s in SIDES for z in ZONES}
    W = trial.weight
    trace, effort, lp, ucopy, dus, uprev, integ = [], [], {}, [0.], [], [0.], [0.]

    def felt(d):
        z = touch.read(d)
        load = {s: sum(z[f'{s}_{k}'] for k in ZONES) for s in SIDES}
        knees = {s: z[f'{s}_thigh_wide'] + z[f'{s}_shin_wide'] for s in SIDES}
        share = sign * (load['left'] - load['right']) / W
        kn = sign * (knees['left'] - knees['right']) / W
        R, p0 = d.xmat[pel].reshape(3, 3), d.xpos[pel]
        y = {k: float((R.T @ (d.site_xpos[i] - p0))[1]) for k, i in sites.items()}
        F = {k: max(z[k], 0.) for k in sites}
        tot = sum(F.values())
        cop = (sum(F[k] * y[k] for k in sites) / tot - np.mean(list(y.values()))) * sign if tot > 1e-6 else 0.
        return {'share': share, 'knees': kn, 'cop': float(cop)}

    def ease(t, i):
        return .2 * max(0., min(1., (580 - 2 * i) / 220)) if i >= 80 else 0.

    def adjust(t, i, target):
        local = i - THIRD
        if 370 < local < 695:
            target[cols] += wave[local] * change
        k = i - round(onset / .002)
        if k < 0:
            return
        d = t.b.data
        c = float((d.subtree_com[pel][1] - t.com[1]) * sign)
        raw = felt(d)
        if tau > 0:  # felt signals low-passed (a slow receptor / integrating neuron); the oracle stays raw
            a_ = .002 / tau
            for key, val in raw.items():
                lp[key] = val if key not in lp else lp[key] + a_ * (val - lp[key])
            f = dict(lp)
        else:
            f = raw
        f['oracle'] = c
        if record:
            trace.append(f)
        if u_const is not None:  # open-loop probe: a known push along the shift direction
            u = u_const * min(1., k / 25)
            effort.append(abs(u))
            target -= u * sv
        elif ref is not None and (kp or ki):
            e = f[signal] - ref[min(k, len(ref) - 1)][signal]
            if ecopy:  # efference copy: remove the felt consequence of the toddler's own push (low-passed like the cue)
                e -= ecopy * ucopy[0]
            if kernel is not None and dus:  # internal model: felt response to its own pushes, learned by a probe push
                L = min(len(dus), len(kernel))
                e -= float(np.dot(np.array(dus[-L:])[::-1], kernel[:L]))
            if ki:  # slow integral action: build the correction over seconds, slower than the push's own transient
                integ[0] += ki * e * .002 * min(1., k / 200)
                u = integ[0] + kp * e
            else:
                u = kp * e
            u = float(np.clip(u, -1.5, 1.5)) * min(1., k / 200)
            effort.append(abs(u))
            target -= u * sv
            a_ = .002 / tau if tau > 0 else 1.
            ucopy[0] += a_ * (u - ucopy[0])
            dus.append(u - uprev[0])
            uprev[0] = u

    frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                       ease=ease, diagnostic=adjust, third_advance="stiffness")
    r = score(frames, trial.dt, 3)
    s = r["scores"][-1]
    out = dict(seed=seed, flip=flip, signal=signal, kp=kp, passed=r["through_touchdown"], strict=r["strict"],
               first_violation=r["first_violation"], third_clear_s=s["seconds"], third_first_loss=s["first_loss"],
               mean_abs_u=round(float(np.mean(effort)), 4) if effort else 0.)
    return (out, trace) if record else out


TAU = 0.0


def _base(args):
    return run(args[0], args[1], record=True, tau=TAU)


def _job(args):
    seed, flip, signal, kp, ref, tau = args[:6]
    kern = args[6] if len(args) > 6 else None
    r = run(seed, flip, signal, kp, ref, tau=tau, kernel=kern)
    r['tau'] = tau
    r['internal_model'] = kern is not None
    return r


def probe_kernel(ref, tau, signal, u0=0.1, n=750):
    """The toddler's own probe push (start 6741, constant u0 from the onset): felt change per unit push, per tick.
    Its fast part is the push itself pressing on the contacts; the slow part includes the weight moving."""
    _, S = run(6741, False, record=True, tau=tau, u_const=u0)
    step = np.array([(S[t][signal] - ref[t][signal]) / u0 for t in range(n)])
    return np.diff(np.concatenate([[0.], step]))[::1].cumsum()  # unit-step response (the probe ramps in over 50 ms)


def slopes(ref):
    """dc/dsignal over the reference hold 6.5-8.0 s (least squares through the reference's own mean)."""
    n = round(1.5 / .002)
    c = np.array([r['oracle'] for r in ref[:n]])
    out = {'oracle': 1.0}
    for s in SIGNALS[1:]:
        f = np.array([r[s] for r in ref[:n]])
        fc, cc = f - f.mean(), c - c.mean()
        out[s] = float((fc @ cc) / max(fc @ fc, 1e-12))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=('track', 'screen', 'test'))
    ap.add_argument('--seeds', type=int, nargs='+', required=True)
    ap.add_argument('--signal', choices=SIGNALS, default='cop')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--scales', type=float, nargs='+', default=[1 / 3, 1., 3.], help='screen: gain scales')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--model', action='store_true', help='screen/test with the internal model of its own push')
    ap.add_argument('--gains', type=float, nargs='+', default=None, help='with --model: absolute gains to screen')
    ap.add_argument('--tau', type=float, nargs='+', default=[0.0], help='low-pass time constant(s) of the felt signals, s')
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    global TAU
    TAU = a.tau[0]
    refs = {t: run(6741, False, record=True, tau=t)[1] for t in a.tau}
    ref = refs[a.tau[0]]
    k = slopes(ref)
    with ProcessPoolExecutor(a.workers) as pool:
        if a.mode == 'track':
            worlds = [(s, False) for s in a.seeds]
            res = list(pool.map(_base, worlds))
            n0, n1 = 0, round(2.5 / .002)  # 6.5 .. 9.0 s
            rows = {}
            for sig in SIGNALS[1:]:
                dc, df, per = [], [], {}
                for (seed, _), (_, tr) in zip(worlds, res):
                    c = np.array([r['oracle'] - q['oracle'] for r, q in zip(tr[n0:n1], ref[n0:n1])])
                    f = np.array([r[sig] - q[sig] for r, q in zip(tr[n0:n1], ref[n0:n1])])
                    dc.append(c), df.append(f)
                    per[seed] = round(float(np.corrcoef(c, f)[0, 1]), 3) if c.std() > 0 and f.std() > 0 else None
                dc, df = np.concatenate(dc), np.concatenate(df)
                r = float(np.corrcoef(dc, df)[0, 1])
                rows[sig] = {'r2_deviation': round(r * r, 3), 'sign': int(np.sign(r)), 'per_start_r': per,
                             'slope_ref': round(k[sig], 4)}
                print(sig, rows[sig], flush=True)
            a.out.open('x').write(json.dumps({'window_s': [6.5, 9.0], 'rows': rows}, indent=1))
            return
        if a.mode == 'screen' and a.model:
            jobs = []
            for sig in ('share', 'cop'):
                kern = probe_kernel(ref, TAU, sig)
                gains = a.gains or ([1., 2., 4., 8.] if sig == 'share' else [15., 30., 60., 120.])
                jobs += [(s, f, sig, g, ref, TAU, kern) for g in gains for s in a.seeds for f in (False, True)]
        elif a.mode == 'test' and a.model:
            kern = probe_kernel(ref, TAU, a.signal)
            jobs = [(s, f, 'oracle', 0., ref, TAU) for s in a.seeds for f in (False, True)]
            jobs += [(s, f, a.signal, a.scale, ref, TAU, kern) for s in a.seeds for f in (False, True)]
        elif a.mode == 'screen':
            jobs = [(s, f, 'oracle', KP_ORACLE, ref, 0.) for s in a.seeds for f in (False, True)]
            for t in a.tau:
                kt = slopes(refs[t])
                jobs += [(s, f, sig, KP_ORACLE * kt[sig] * sc, refs[t], t) for sig in SIGNALS[1:] for sc in a.scales
                         for s in a.seeds for f in (False, True)]
        else:
            jobs = [(s, f, sig, KP_ORACLE * k[sig] * sc, ref, TAU) for sig, sc in (('oracle', 0.), (a.signal, a.scale))
                    for s in a.seeds for f in (False, True)]
        with a.out.open('x') as fh:
            for r in pool.map(_job, jobs):
                r['slope'] = slopes(refs[r['tau']])[r['signal']] if r['tau'] in refs else k[r['signal']]
                if a.model and r['signal'] != 'oracle':
                    r['slope'] = r['kp'] / KP_ORACLE  # gains are absolute with the internal model
                print(json.dumps(r), file=fh, flush=True)
                print(r['signal'], round(r['kp'], 3), r['seed'], r['flip'], r['passed'], r['first_violation'], r['mean_abs_u'], flush=True)


if __name__ == '__main__':
    main()
