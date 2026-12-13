"""Perfect-knowledge ablation for the kneeling toddler's third palm lift (mechanics or cognition?).

Codex's best clock (toddler_support_grade.py at .2 graded ease, +6 degree returning-shoulder roll on the
landing waves, earlier third stiffness) is open loop: timed joint targets, a joint servo, no knowledge of
where the body's weight is. It passes 6741, 6747, 6811, 6817 and fails 6743, 6813 (8/12 with mirrors).

Here the third attempt (t >= 8 s; the first two lifts stay byte-identical) gets ORACLE feedback from the
simulator: the true lateral centre of mass c (toward the planted side, metres from the start pose) and its
velocity v. The joint targets move along the script's own weight-shift direction by
    -(Kp (c - c_ref) + Kd (v - v_ref)) * shift_vector
where c_ref, v_ref are the passing start 6741's trajectory. A pass with this oracle shows the body CAN do the
lift from that start, so the open-loop failure is a lack of knowledge (cognition). No pass at any gain
leaves mechanics (or a wrong action direction) as the limit.

    python -B biped/oracle_palm.py --seeds 6741 6743 6747 --grid --out dev.jsonl
    python -B biped/oracle_palm.py --seeds 6811 6813 6817 --kp 30 --kd 3 --out test.jsonl
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from toddler_pair import Trial, REFERENCE, alternating_pair, mirrored_torques  # noqa: E402
from toddler_support import score  # noqa: E402

THIRD = 4000  # tick where the third attempt starts (2 x 4 s at 2 ms)
# c is measured in the FIRST attempt's frame and the shift vector is the first attempt's (unmirrored) lean,
# so u * shift_vector moves c the same way in every attempt; the oracle can start before the third one.
GRID = [(kp, kd) for kp in (0., 3., 10., 30.) for kd in (0., 1., 3., 10.)] + [(-10., 0.), (-10., -3.)]


def shift_vector(trial, x, flip):
    hp, hr, hy, sr, sp, sy, roll, pitch, elbow, lp, le = x
    shift = dict(right_hip_pitch=hp, left_hip_pitch=hp, right_hip_roll=hr, left_hip_roll=-hr,
                 right_hip_yaw=hy, left_hip_yaw=-hy, right_shoulder_roll=roll,
                 right_shoulder_pitch=pitch, right_elbow=elbow)
    for level in ('lower', 'upper'):
        shift.update({f'spine_{level}_roll': sr, f'spine_{level}_pitch': sp, f'spine_{level}_yaw': sy})
    values = mirrored_torques(shift, flip)
    return np.deg2rad([values.get(n, 0) for n in trial.names])


def run(seed, flip, kp=0., kd=0., ref=None, record=False, onset=8.0):
    trial = Trial(return_advance=REFERENCE["return_advance"], duration=14.)
    x, targets = alternating_pair()
    lift = "right" if flip else "left"
    cols = [trial.names.index(lift + "_shoulder_" + axis) for axis in ("pitch", "roll")]
    change = np.deg2rad([0, 6])
    wave = sum(trial.landing)
    sv = shift_vector(trial, x, flip)
    sign = 1 if flip else -1
    pel = trial.b.model.body('pelvis').id
    trace, effort = [], []

    def ease(t, i):  # Codex's .2 graded ease on the third transfer
        return .2 * max(0., min(1., (580 - 2 * i) / 220)) if i >= 80 else 0.

    def adjust(t, i, target):
        local = i - THIRD
        if 370 < local < 695:
            target[cols] += wave[local] * change
        k = i - round(onset / .002)
        if k < 0:
            return
        d = t.b.data
        mujoco.mj_subtreeVel(t.b.model, d)
        c = float((d.subtree_com[pel][1] - t.com[1]) * sign)
        v = float(d.subtree_linvel[pel][1] * sign)
        if record:
            trace.append((c, v))
        if ref is not None and (kp or kd):
            cr, vr = ref[min(k, len(ref) - 1)]
            u = kp * (c - cr) + kd * (v - vr)
            u = float(np.clip(u, -1.5, 1.5)) * min(1., k / 200)  # at most 1.5 x the scripted shift, 0.4 s fade-in
            effort.append(abs(u))
            target -= u * sv

    frames = trial.run(x, seed, flip, test=True, **targets, intermediate_scales=(.75,),
                       ease=ease, diagnostic=adjust, third_advance="stiffness")
    r = score(frames, trial.dt, 3)
    s = r["scores"][-1]
    out = dict(seed=seed, flip=flip, kp=kp, kd=kd, passed=r["through_touchdown"], strict=r["strict"],
               first_violation=r["first_violation"], third_clear_s=s["seconds"], third_first_loss=s["first_loss"],
               mean_abs_u=round(float(np.mean(effort)), 4) if effort else 0.)
    return (out, trace) if record else out


def reference(onset):
    _, tr = run(6741, False, record=True, onset=onset)
    return tr


def _job(args):
    seed, flip, kp, kd, ref, onset = args
    r = run(seed, flip, kp, kd, ref, onset=onset)
    r['onset'] = onset
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--kp", type=float, default=0.)
    ap.add_argument("--kd", type=float, default=0.)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--onset", type=float, nargs="+", default=[8.0], help="seconds when the oracle feedback starts (0.4 s fade-in)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    gains = GRID if a.grid else [(0., 0.), (a.kp, a.kd)]
    jobs = []
    for on in a.onset:
        ref = reference(on)
        jobs += [(s, f, kp, kd, ref, on) for kp, kd in gains for s in a.seeds for f in (False, True)]
    with a.out.open("x") as fh, ProcessPoolExecutor(a.workers) as pool:
        for r in pool.map(_job, jobs):
            print(json.dumps(r), file=fh, flush=True)
            print(r["onset"], r["seed"], r["flip"], r["kp"], r["kd"], r["passed"], r["third_clear_s"], r["third_first_loss"],
                  r["first_violation"], r["mean_abs_u"], flush=True)


if __name__ == "__main__":
    main()
