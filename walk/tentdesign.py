"""Design phase (owner, 2026-12-05: "correct the mechanical designs first ... run a design phase with inverse kinematics for us to
understand what the joints and muscles should be able to do"). No learning here.

For targets spread over the area the tentacle should reach (radius 0.3-1.55 m from the base, angle +-1.4 rad from straight down,
at least 15 cm below the ceiling), find the pose that holds the tip on the target with the LEAST strength, for a given design:
  minimise g  subject to  tip(q) = target,  |q_k| <= JMAX,  and every joint's static torque within its actuator's reach at g:
    motor:  -g s_k <= tau_k <= g s_k
    muscle pair with set point m (as in tentacle.xml: k m = g s_k, pull fades as the joint nears m):
            -g s_k (1 + q_k/m) <= tau_k <= g s_k (1 - q_k/m)
  tau_k = gravity torque (MuJoCo mj_inverse, exact masses) + bending stiffness STIFFK s_k q_k; s_k = hold(k) as in tentacle.py.
g is then the smallest strength (in units of hold, the same unit as GEARK) that can hold that target at all. The current body has
GEARK 1.5 and muscles with m 0.6. Static only: moving there and damping need more (we report the share reachable with 1.5x margin).

  python tentdesign.py            -> results/tentdesign.json, results/tentdesign.png
"""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import mujoco
from scipy.optimize import minimize
import tentacle as tt

N = int(os.environ.get('N', '8'))
JMAXES = (0.6, 0.9, 1.2, 1.5, 2.0)
ACTS = (('motor', None), ('muscle', 0.6), ('muscle', 1.2), ('muscle', 1.8), ('muscle', 2.4))
STIFFS = (0.3, 0.0)
_m = _d = _S = None


def model():
    global _m, _d, _S
    if _m is None:
        _m = mujoco.MjModel.from_xml_string(tt.xml(N, stiff=0.0, damp=0.0, floor=False, ceiling=False, limited=False)); _d = mujoco.MjData(_m)
        _S = tt.hold(N)[0]
    return _m, _d, _S


def tip_tau(q):
    m, d, S = model(); d.qpos[:N] = q; d.qvel[:] = 0; d.qacc[:] = 0; mujoco.mj_inverse(m, d)
    bid = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f's{k}') for k in range(N)]
    R = d.xmat[bid[-1]].reshape(3, 3); tip = d.xpos[bid[-1]] + R @ np.array([0, 0, -tt.LENGTH / N])
    return tip[[0, 2]].copy(), d.qfrc_inverse[:N].copy()


def targets():
    P = []
    for r in np.linspace(0.3, 1.55, 11):
        for a in np.linspace(-1.4, 1.4, 15):
            if r * np.cos(a) >= 0.15: P.append((r, a))
    return P


def solve(args):
    """least strength that holds the tip on (r, a) for one design; returns (g, tip error m, q)"""
    (r, a), jmax, act, mset, stiffk, seed = args
    m_, d_, S = model(); p = np.array([r * np.sin(a), tt.BASEZ - r * np.cos(a)]); rng = np.random.default_rng(seed)

    def cons_tip(x): return tip_tau(x[:N])[0] - p

    def cons_act(x):
        q, g = x[:N], x[N]; tau = tip_tau(q)[1] + stiffk * S * q
        if act == 'motor': return np.concatenate([g * S - tau, g * S + tau])
        return np.concatenate([g * S * (1 - q / mset) - tau, g * S * (1 + q / mset) + tau])

    best = (np.inf, np.inf, None)
    for st in range(8):
        # starts: uniform curls of both signs and random poses, scaled so some begin near the target distance
        if st < 4: q0 = np.full(N, (1 if st % 2 else -1) * (st // 2 + 1) * 0.25 * min(jmax, 1.2)); q0[0] = a * 0.5
        else: q0 = rng.uniform(-jmax, jmax, N) * 0.7
        x0 = np.concatenate([q0, [5.0]])
        try:
            res = minimize(lambda x: x[N], x0, method='SLSQP', bounds=[(-jmax, jmax)] * N + [(0, 50)],
                           constraints=[dict(type='eq', fun=cons_tip), dict(type='ineq', fun=cons_act)], options=dict(maxiter=300, ftol=1e-7))
        except Exception: continue
        q, g = res.x[:N], res.x[N]; err = float(np.hypot(*cons_tip(res.x))); viol = float(max(0, -cons_act(res.x).min()) / S.min())
        if err < 0.01 and viol < 1e-3 and g < best[0]: best = (float(g), err, q.tolist())
        elif best[0] == np.inf and err < best[1]: best = (np.inf, err, q.tolist())
    return best


def main():
    P = targets(); jobs, keys = [], []
    for stiffk in STIFFS:
        for jmax in JMAXES:
            for act, mset in ACTS:
                if stiffk != 0.3 and jmax not in (1.2, 2.0): continue
                for i, (r, a) in enumerate(P):
                    jobs.append(((r, a), jmax, act, mset, stiffk, i)); keys.append((stiffk, jmax, act, mset, i))
    t0 = time.time()
    with Pool(int(os.environ.get('PROCS', '4'))) as pool: out = pool.map(solve, jobs, chunksize=4)
    res = {}
    for (stiffk, jmax, act, mset, i), (g, err, q) in zip(keys, out):
        res.setdefault(f'stiff{stiffk}_jmax{jmax}_{act}{"" if mset is None else mset}', []).append(dict(r=P[i][0], a=P[i][1], g=g, err=err, q=q))
    json.dump(dict(n=N, targets=len(P), seconds=round(time.time() - t0), designs=res), open(f'{HERE}/results/tentdesign{"" if N == 8 else N}.json', 'w'))
    print('done', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__' and len(sys.argv) == 1: main()


def report():
    """figure + per-design summary: share of targets held with strength <= GEARK 1.5, with 1.5x margin, strength needed for 95% with margin,
    the joint that limits, and the joint angles the least-strength poses use"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    J = json.load(open(f'{HERE}/results/tentdesign.json')); D = J['designs']; S = model()[2]; summ = {}
    for k, v in D.items():
        g = np.array([x['g'] for x in v]); fin = np.isfinite(g); lim = np.zeros(N); Q = []
        stiffk = float(k.split('_')[0][5:]); mset = None if 'motor' in k else float(k.split('muscle')[1])
        for x in v:
            if not np.isfinite(x['g']): continue
            q = np.array(x['q']); tau = tip_tau(q)[1] + stiffk * S * q; Q.append(np.abs(q))
            cap = np.ones(N) if mset is None else np.where(tau > 0, 1 - q / mset, 1 + q / mset)
            lim[np.argmax(np.abs(tau) / (S * np.maximum(cap, 1e-6)))] += 1
        Q = np.array(Q)
        summ[k] = dict(holdable_any_strength=float(fin.mean()), held_at_gear_1_5=float((g <= 1.5).mean()), held_at_1_5_with_1_5x_margin=float((g <= 1.0).mean()),
                       strength_for_95pct_with_margin=float(1.5 * np.quantile(np.where(fin, g, 1e9), 0.95)) if fin.mean() >= 0.95 else None,
                       limiting_joint_share=(lim / max(1, lim.sum())).round(2).tolist(), joint_angle_p90=np.quantile(Q, 0.9, axis=0).round(2).tolist() if len(Q) else None)
    json.dump(summ, open(f'{HERE}/results/tentdesign_summary.json', 'w'), indent=1)
    show = [('stiff0.3_jmax1.2_muscle0.6', 'now: muscles, set point 0.6'), ('stiff0.3_jmax1.2_muscle1.2', 'muscles, set point 1.2'),
            ('stiff0.3_jmax1.2_motor', 'now: motors'), ('stiff0.3_jmax1.2_muscle2.4', 'proposed: muscles, set point 2.4')]
    fig, ax = plt.subplots(3, 4, figsize=(18, 15), gridspec_kw=dict(height_ratios=[1.1, 1, 1], hspace=0.45))
    for j, (k, lab) in enumerate(show):
        v = D[k]; a = ax[0, j]; g = np.array([x['g'] for x in v]); P = np.array([[x['r'] * np.sin(x['a']), -x['r'] * np.cos(x['a'])] for x in v])
        sc = a.scatter(P[:, 0], P[:, 1], c=np.where(np.isfinite(g), np.minimum(g, 3), 3), cmap='viridis_r', vmin=0, vmax=3, s=40, edgecolors='none')
        a.scatter(P[~np.isfinite(g), 0], P[~np.isfinite(g), 1], marker='x', c='red', s=30)
        a.plot(0, 0, 'ks'); a.set_aspect('equal'); a.set_xlim(-1.7, 1.7); a.set_ylim(-1.7, 0.2); a.set_title(f'{lab}\nheld at today\'s strength: {100 * np.mean(g <= 1.5):.0f}%', fontsize=10)
        # three least-strength poses: near, middle, far
        for (r0, a0), col in (((0.425, 0.84), 'C3'), ((0.8, -0.56), 'C1'), ((1.3, 1.2), 'C0')):
            x = min(v, key=lambda x: (x['r'] - r0) ** 2 + (x['a'] - a0) ** 2)
            if x['q'] is None or not np.isfinite(x['g']): continue
            m_, d_, _ = model(); d_.qpos[:N] = x['q']; mujoco.mj_kinematics(m_, d_); pts = [d_.xpos[mujoco.mj_name2id(m_, mujoco.mjtObj.mjOBJ_BODY, f's{i}')][[0, 2]] for i in range(N)]
            pts.append(tip_tau(np.array(x['q']))[0]); pts = np.array(pts) - [0, tt.BASEZ]; a.plot(pts[:, 0], pts[:, 1], '-o', color=col, ms=2, lw=2)
    fig.colorbar(sc, ax=ax[0, :].tolist(), orientation='horizontal', shrink=0.5, pad=0.08, label='least strength that holds the tip there (x hold; today 1.5). Red x: no pose holds it at any strength')
    gs = np.linspace(0, 3, 121)
    for jj, (grp, title) in enumerate(((['stiff0.3_jmax1.2_motor', 'stiff0.3_jmax1.2_muscle0.6', 'stiff0.3_jmax1.2_muscle1.2', 'stiff0.3_jmax1.2_muscle1.8', 'stiff0.3_jmax1.2_muscle2.4'], 'actuator (joint range 1.2, spring 0.3)'),
                                       (['stiff0.3_jmax0.6_motor', 'stiff0.3_jmax0.9_motor', 'stiff0.3_jmax1.2_motor', 'stiff0.3_jmax2.0_motor'], 'joint range (motors)'),
                                       (['stiff0.3_jmax1.2_muscle2.4', 'stiff0.0_jmax1.2_muscle2.4', 'stiff0.3_jmax1.2_muscle1.2', 'stiff0.0_jmax1.2_muscle1.2'], 'bending spring 0.3 vs 0'))):
        a = ax[1, jj]
        for k in grp:
            g = np.array([x['g'] for x in D[k]]); a.plot(gs, [(g <= t).mean() * 100 for t in gs], label=k.replace('stiff', 'spring ').replace('_jmax', ', range ').replace('_', ', '))
        a.axvline(1.5, c='k', ls=':', lw=1); a.axvline(1.0, c='grey', ls=':', lw=1); a.set_xlabel('strength (x hold)'); a.set_ylabel('% of targets held'); a.set_title(title, fontsize=10); a.legend(fontsize=7)
    a = ax[1, 3]; k = 'stiff0.3_jmax2.0_motor'; Q = np.array([np.abs(x['q']) for x in D[k] if np.isfinite(x['g'])])
    a.boxplot(Q, whis=(5, 95), showfliers=False); a.axhline(1.2, c='k', ls=':'); a.set_xlabel('joint (1 = at the ceiling)'); a.set_ylabel('|angle| used (rad)')
    a.set_title('angles the least-strength poses use\n(motors, range 2.0 so the range does not decide)', fontsize=10)
    bins = ((0.3, 0.55), (0.55, 0.95), (0.95, 1.3), (1.3, 1.56)); dk = [('stiff0.3_jmax1.2_muscle0.6', 'muscles 0.6 (now)'), ('stiff0.3_jmax1.2_muscle1.2', 'muscles 1.2'),
          ('stiff0.3_jmax1.2_muscle2.4', 'muscles 2.4'), ('stiff0.0_jmax1.2_muscle2.4', 'muscles 2.4, no spring'), ('stiff0.3_jmax1.2_motor', 'motors (now)')]
    def hres(gear, k, fast=''):
        f = f'{HERE}/results/tentdesign_hold_motor_kd0.1_gear{gear}.json' if 'motor' in k and not fast else f'{HERE}/results/tentdesign_hold_gear{gear}{fast}{"_motor" if "motor" in k and fast else ""}.json'
        return json.load(open(f))[k]
    for jj, gear in enumerate(('1.5', '3.0')):
        a = ax[2, jj]
        for i, (k, lab) in enumerate(dk):
            v = hres(gear, k); e = np.array([np.inf if x['err'] is None else x['err'] for x in v]); r = np.array([x['r'] for x in v])
            a.bar(np.arange(4) + 0.16 * (i - 2), [100 * np.mean(e[(r >= lo) & (r < hi)] < 0.1) for lo, hi in bins], 0.16, label=lab)
        a.set_xticks(range(4)); a.set_xticklabels([f'{lo}-{hi} m' for lo, hi in bins]); a.set_ylabel('% within 10 cm after 5 s'); a.set_ylim(0, 105)
        a.set_title(f'in simulation, strength {gear}' + (' (today)' if gear == '1.5' else ' (double)') + '\njoint feedback + gravity compensation', fontsize=10); a.legend(fontsize=7)
    a = ax[2, 2]
    for i, (k, lab) in enumerate(dk):
        try: v = hres('3.0', k, '_fast')
        except KeyError: continue
        t = np.array([np.nan if x.get('t_settle') is None else x['t_settle'] for x in v]); r = np.array([x['r'] for x in v])
        a.bar(np.arange(4) + 0.16 * (i - 2), [np.nanmedian(t[(r >= lo) & (r < hi)]) if np.isfinite(t[(r >= lo) & (r < hi)]).any() else 0 for lo, hi in bins], 0.16, label=lab, color=f'C{i}')
    a.set_xticks(range(4)); a.set_xticklabels([f'{lo}-{hi} m' for lo, hi in bins]); a.set_ylabel('median s until the tip stays within 10 cm'); a.axhline(2.0, c='k', ls=':', lw=1)
    a.set_title('reach time, strength 3.0, reference jumps in 0.2 s\n(dotted: 2 s per target in the reach task; 0 = never)', fontsize=10); a.legend(fontsize=7)
    ax[2, 3].axis('off')
    fig.savefig(f'{HERE}/results/tentdesign.png', dpi=90, bbox_inches='tight'); print(json.dumps(summ, indent=0)[:4000])


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'report': report()


KP, KD, RAMP = float(os.environ.get('KP', '2.0')), float(os.environ.get('KD', '0.5')), float(os.environ.get('RAMP', '2.0'))
GCOMP = int(os.environ.get('GCOMP', '1'))   # 1: compensate gravity at the current pose (0: the target pose's torque, scaled by the ramp; the first runs)
if 'GEAR' in os.environ: tt.GEARK = float(os.environ['GEAR'])   # hold test only: actuator strength in the simulation


def hold_test(key, secs=float(os.environ.get('SECS', '5')), cocon=0.1):
    """check in the full simulation (muscle model, damping, gear 1.5): command each target's least-strength pose by its static
    activations alone (no feedback; the muscles' own spring holds it), starting from hanging straight. Tip error after secs."""
    D = json.load(open(f'{HERE}/results/tentdesign.json'))['designs'][key]; stiffk = float(key.split('_')[0][5:]); mset = None if 'motor' in key else float(key.split('muscle')[1])
    if mset is not None: tt.MUSCTH = mset
    m = mujoco.MjModel.from_xml_string(tt.xml(N, stiff=stiffk, gear=tt.GEARK, floor=False, ceiling=False, muscles=mset is not None)); d = mujoco.MjData(m); S = model()[2]
    aid = lambda nm: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, nm); out = []
    for x in D:
        if not np.isfinite(x['g']): out.append(dict(r=x['r'], err=None, sat=None)); continue
        q = np.array(x['q']); tau = tip_tau(q)[1] + stiffk * S * q; mujoco.mj_resetData(m, d); sat = 0; dist = []; jv = 0.0
        for it in range(int(secs / m.opt.timestep)):
            fr = min(1.0, it * m.opt.timestep / RAMP); qr = fr * q   # the reference moves from hanging to the pose over RAMP s
            if KP and GCOMP: tff = tip_tau(d.qpos[:N].copy())[1] + stiffk * S * d.qpos[:N]   # gravity + spring at the CURRENT pose (computed torque)
            else: tff = fr * tau
            tc = tff + KP * S * (qr - d.qpos[:N]) - KD * S * d.qvel[:N] if KP else tau   # feedforward + joint PD (KP = 0: feedforward alone)
            if mset is None:
                u = tc / (tt.GEARK * S); sat += np.abs(u).max() > 1; d.ctrl[[aid(f'm{k}') for k in range(N)]] = np.clip(u, -1, 1)
            else:
                k_ = tt.GEARK * S / mset; qa = d.qpos[:N] if KP else q
                for j in range(N):
                    if tc[j] >= 0: aL = cocon; aR = (tc[j] / k_[j] + aL * (mset + qa[j])) / max(mset - qa[j], 1e-3)
                    else: aR = cocon; aL = (-tc[j] / k_[j] + aR * (mset - qa[j])) / max(mset + qa[j], 1e-3)
                    sat += max(aR, aL) > 1; d.ctrl[aid(f'mR{j}')] = np.clip(aR, 0, 1); d.ctrl[aid(f'mL{j}')] = np.clip(aL, 0, 1)
            mujoco.mj_step(m, d)
            if it % 10 == 0:
                bt = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f's{N - 1}'); tp = (d.xpos[bt] + d.xmat[bt].reshape(3, 3) @ np.array([0, 0, -tt.LENGTH / N]))[[0, 2]]
                dist.append(np.hypot(*(tp - np.array([x['r'] * np.sin(x['a']), tt.BASEZ - x['r'] * np.cos(x['a'])])))); jv = max(jv, float(np.abs(d.qvel[:N]).max()))
        sat = float(sat / (secs / m.opt.timestep)); dist = np.array(dist); far = np.nonzero(dist >= 0.1)[0]
        tset = None if dist[-1] >= 0.1 else float((far[-1] + 1 if len(far) else 0) * 10 * m.opt.timestep)   # time after which the tip stays within 10 cm
        bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f's{N - 1}'); R = d.xmat[bid].reshape(3, 3); tip = (d.xpos[bid] + R @ np.array([0, 0, -tt.LENGTH / N]))[[0, 2]]
        p = np.array([x['r'] * np.sin(x['a']), tt.BASEZ - x['r'] * np.cos(x['a'])]); out.append(dict(r=x['r'], err=float(np.hypot(*(tip - p))), sat=sat, t_settle=tset, max_joint_speed=jv))
    return out


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'hold':
    keys = sys.argv[2:] or ['stiff0.3_jmax1.2_motor', 'stiff0.3_jmax1.2_muscle0.6', 'stiff0.3_jmax1.2_muscle1.2', 'stiff0.0_jmax1.2_muscle2.4', 'stiff0.3_jmax1.2_muscle2.4', 'stiff0.0_jmax1.2_muscle1.8']
    with Pool(4) as pool: R = dict(zip(keys, pool.map(hold_test, keys)))
    json.dump(R, open(f'{HERE}/results/tentdesign_hold_gear{tt.GEARK}{'' if GCOMP else '_ffonly'}{os.environ.get('HTAG', '')}.json', 'w'), indent=1)
    for k, v in R.items():
        e = np.array([np.inf if x['err'] is None else x['err'] for x in v]); r = np.array([x['r'] for x in v])
        print(f'gear {tt.GEARK} {k:30s} within 10 cm: all {100 * np.mean(e < 0.1):3.0f}%  ' + '  '.join(f'{a}-{b} m {100 * np.mean(e[(r >= a) & (r < b)] < 0.1):3.0f}%' for a, b in ((0.3, 0.55), (0.55, 0.95), (0.95, 1.3), (1.3, 1.56))) + f'   median err (holdable) {100 * np.median(e[np.isfinite(e)]):.1f} cm')
