"""Flight world, first milestone (owner: "Would we overwhelm the machine if we already start building the room and simulation?" -> "Yes";
plan in walk/PLAN_flight.md). A fruit-fly-sized body in 3-D with stroke-averaged quasi-steady wing forces, a hand-written hover controller
(the check that the world is flyable before anything learns), and the isometric "room" animation with a close-up inset of a geometric fly
whose wings are drawn as cartoon trails.
  python flight.py checks       physics sanity + hand controller tests  -> results/flight_checks.json
  python flight.py show         animation                                -> results/flight_hover.gif
Physics (SI units). Body: 1 mg, wings 2.5 mm, 2 mm^2 each, 200 beats/s. Per wing and per beat (averaged over the stroke):
  lift L = 0.5 rho S CL(alpha) U^2,  U^2 = (r2 R pi f Phi)^2 / 2   (sinusoidal sweep of amplitude Phi; r2 = 0.55)
  CL(alpha) = 0.225 + 1.58 sin(2.13 alpha - 7.2 deg) (robotic-fly fit, Dickinson's group 1999; checked only against the write-up in PLAN_flight.md)
Lift acts along the body's up axis (stroke plane level in the body). Controls (per step): stroke amplitude left / right (roll and total lift),
mean stroke position (moves the centre of lift forward/back: pitch), a yaw asymmetry (yaw), angle of attack fixed at 40 deg.
Rotations are damped (flapping counter-torque, time constant ~50 ms); translation is damped (flapping counter-force); gravity; optional gusts.
Flying forward = tilting the body, as a fly (and a helicopter) does."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
RHO, G = 1.2, 9.81
M, R, S, F, R2 = 1.0e-6, 2.5e-3, 2.0e-6, 200.0, 0.55
I = np.array([2e-13, 5e-13, 4e-13])                 # roll, pitch, yaw inertia (kg m^2)
CROT = I / 0.05                                       # rotational damping: time constant 50 ms
BTR = 4e-6                                            # translational damping (N per m/s): ~1 m/s at a 20 deg tilt
AOA = np.deg2rad(40.0); DT = 5e-4


def CL(a): return 0.225 + 1.58 * np.sin(np.deg2rad(2.13 * np.rad2deg(a) - 7.2))


def lift(phi):   # one wing, stroke amplitude phi (rad)
    return 0.5 * RHO * S * CL(AOA) * (R2 * R * np.pi * F * phi) ** 2 / 2


PHI_HOVER = float(np.sqrt(M * G / 2 / lift(1.0)))    # amplitude at which two wings carry the weight


def rot(axis_angle):
    th = np.linalg.norm(axis_angle)
    if th < 1e-12: return np.eye(3)
    k = axis_angle / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def euler(Rm):   # body->world rotation -> roll, pitch, yaw (ZYX)
    return np.arctan2(Rm[2, 1], Rm[2, 2]), -np.arcsin(np.clip(Rm[2, 0], -1, 1)), np.arctan2(Rm[1, 0], Rm[0, 0])


class Fly:
    def __init__(s, p=(0.15, 0.15, 0.10), seed=0):
        s.p = np.array(p, float); s.v = np.zeros(3); s.Rm = np.eye(3); s.w = np.zeros(3); s.rng = np.random.default_rng(seed); s.gust = np.zeros(3); s.t = 0.0
        s.u = dict(phiL=PHI_HOVER, phiR=PHI_HOVER, phi0=0.0, yaw=0.0)
    def step(s, u, gust=0.0):
        s.u = u; LL, LR = lift(u['phiL']), lift(u['phiR'])
        Fb = np.array([0, 0, LL + LR])                                            # body frame: lift along body up
        tau = np.array([(LR - LL) * 0.6 * R,                                       # roll: more lift on the right rolls left (positive x)
                        -(LL + LR) * R2 * R * np.sin(u['phi0']),                    # pitch: centre of lift moved forward pitches nose up (negative y torque)
                        0.1 * u['yaw'] * (LL + LR) * R])                           # yaw: empirical asymmetry
        if gust and s.rng.random() < DT / 0.3: s.gust = gust * M * G * s.rng.normal(0, 1, 3) * np.array([1, 1, 0.3])
        Fw = s.Rm @ Fb + np.array([0, 0, -M * G]) - BTR * s.v + s.gust
        s.v = s.v + Fw / M * DT; s.p = s.p + s.v * DT
        s.w = s.w + (tau - CROT * s.w - np.cross(s.w, I * s.w)) / I * DT; s.Rm = s.Rm @ rot(s.w * DT)
        if int(s.t / DT) % 200 == 0: U, _, Vt = np.linalg.svd(s.Rm); s.Rm = U @ Vt
        s.t += DT
        if s.p[2] < 0: s.p[2] = 0; s.v[:] = 0                                      # floor
        return s


class HoverController:
    """Cascaded hand controller: position -> desired tilt and lift; attitude -> stroke settings."""
    def __init__(s, target, kp=40.0, kd=12.0, ka=0.9, kw=0.03): s.target = np.array(target, float); s.kp, s.kd, s.ka, s.kw = kp, kd, ka, kw
    def __call__(f, fly):
        e = f.target - fly.p; a = f.kp * e - f.kd * fly.v                         # desired acceleration (m/s^2)
        a = np.clip(a, [-6, -6, -6], [6, 6, 6])
        roll, pitch, yaw = euler(fly.Rm)
        pitch_d = np.arctan2(a[0] * np.cos(yaw) + a[1] * np.sin(yaw), G + a[2])   # tilt toward the desired horizontal acceleration
        roll_d = -np.arctan2(-a[0] * np.sin(yaw) + a[1] * np.cos(yaw), G + a[2])
        pitch_d, roll_d = np.clip([pitch_d, roll_d], -0.6, 0.6)
        Lneed = M * (G + a[2]) / max(np.cos(roll) * np.cos(pitch), 0.3); phi = PHI_HOVER * np.sqrt(max(Lneed, 0) / (M * G))
        dr = f.ka * (roll_d - roll) - f.kw * fly.w[0]; dp = f.ka * (pitch_d - pitch) - f.kw * fly.w[1]
        return dict(phiL=float(np.clip(phi * (1 - dr), 0, 3.0)), phiR=float(np.clip(phi * (1 + dr), 0, 3.0)), phi0=float(np.clip(-dp, -0.6, 0.6)), yaw=float(np.clip(-0.5 * yaw - 0.02 * fly.w[2], -1, 1)))


def fly_run(ctrl=None, secs=3.0, gust=0.0, start=(0.15, 0.15, 0.10), seed=0, record_every=0, targets=None):
    f = Fly(start, seed); tr = []
    for k in range(int(secs / DT)):
        if targets is not None and ctrl is not None:
            for t0, tgt in targets:
                if f.t >= t0: ctrl.target = np.array(tgt, float)
        u = ctrl(f) if ctrl else dict(phiL=PHI_HOVER, phiR=PHI_HOVER, phi0=0.0, yaw=0.0)
        f.step(u, gust)
        if record_every and k % record_every == 0: tr.append((f.t, f.p.copy(), f.Rm.copy(), dict(u)))
    return f, tr


def checks():
    out = dict(phi_hover_deg=float(np.rad2deg(PHI_HOVER)), lift_at_150deg_over_weight=float(2 * lift(np.deg2rad(150)) / (M * G)), CL_at_40deg=float(CL(AOA)))
    print(f"hover stroke amplitude {out['phi_hover_deg']:.0f} deg (real flies ~140-160); lift at 150 deg = {out['lift_at_150deg_over_weight']:.2f} x weight; CL(40 deg) {out['CL_at_40deg']:.2f}", flush=True)
    rows = {}
    f, _ = fly_run(None, 1.5); rows['no_control_trimmed'] = dict(end=f.p.round(3).tolist())
    f, _ = fly_run(None, 1.5, start=(0.15, 0.15, 0.10)); f2 = Fly((0.15, 0.15, 0.10)); f2.w = np.array([0, 2.0, 0])
    for _ in range(3000): f2.step(dict(phiL=PHI_HOVER, phiR=PHI_HOVER, phi0=0.0, yaw=0.0))
    rows['no_control_small_pitch_kick'] = dict(end=f2.p.round(3).tolist(), pitch_deg=float(np.rad2deg(euler(f2.Rm)[1])))
    for name, gust in (('hand_hover', 0.0), ('hand_hover_gusts', 0.3)):
        devs = []
        for seed in range(5):
            c = HoverController((0.15, 0.15, 0.10)); fl = Fly((0.15, 0.15, 0.10), seed); fl.w = np.array([1.0, -1.0, 0.5]); err = []
            for k in range(int(4.0 / DT)):
                fl.step(c(fl), gust)
                if fl.t > 1.0: err.append(np.linalg.norm(fl.p - c.target))
            devs.append(dict(mean_cm=100 * float(np.mean(err)), max_cm=100 * float(np.max(err))))
        rows[name] = dict(mean_cm=float(np.mean([d['mean_cm'] for d in devs])), worst_max_cm=float(np.max([d['max_cm'] for d in devs])))
    c = HoverController((0.15, 0.15, 0.10)); fl, _ = fly_run(c, 4.0, targets=[(0.0, (0.15, 0.15, 0.10)), (1.0, (0.35, 0.30, 0.20))])
    rows['hand_goto'] = dict(target=[0.35, 0.30, 0.20], end=fl.p.round(3).tolist(), miss_cm=100 * float(np.linalg.norm(fl.p - np.array([0.35, 0.30, 0.20]))))
    for k, v in rows.items(): print(f'{k:28s} {v}', flush=True)
    out['tests'] = rows; json.dump(out, open(f'{HERE}/results/flight_checks.json', 'w'), indent=1); return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'checks': checks()


def show(out=f'{HERE}/results/flight_hover.gif', secs=6.0, every=80):
    """Isometric room + close-up inset, in the style of the owner's pyrography drawing (burnt sepia on pale wood, hand-wobbled lines, stippled
    shading, soft burnt smudges for wings, web-like thin threads; LOG 2026-12-05). Take off, hover, cross the room, turn, land (hand controller)."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    from matplotlib.patches import Ellipse, Polygon
    WOOD, BURN, SCORCH, THREAD = '#e9d3a6', '#3a2212', '#6b4423', '#8a6440'; RM = 0.5; rg = np.random.default_rng(3)
    plan = [(0.0, (0.12, 0.12, 0.12)), (1.4, (0.38, 0.30, 0.26)), (3.0, (0.36, 0.10, 0.18)), (4.4, (0.20, 0.14, 0.0))]
    c = HoverController(plan[0][1]); _, tr = fly_run(c, secs, start=(0.12, 0.12, 0.0), record_every=every, targets=plan); P = np.array([q[1] for q in tr])
    fig = plt.figure(figsize=(7.4, 6.4)); fig.patch.set_facecolor(WOOD)
    yy, xx = np.mgrid[0:300, 0:300]; grain = 0.5 + 0.06 * np.sin(xx / 9 + 3 * np.sin(yy / 40)) + 0.03 * rg.standard_normal((300, 300))   # faint wood grain
    vign = 1 - 0.35 * (((xx - 150) / 150) ** 2 + ((yy - 150) / 150) ** 2); tex = np.clip(grain * vign, 0, 1)
    bg = fig.add_axes([0, 0, 1, 1]); bg.imshow(tex, cmap=matplotlib.colors.LinearSegmentedColormap.from_list('wood', ['#c9a86c', WOOD, '#f3e4c2']), aspect='auto'); bg.axis('off')
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.93], projection='3d', proj_type='ortho'); ins = fig.add_axes([0.62, 0.05, 0.36, 0.34])
    def wob(a, b, n=12, amp=0.004):   # a hand-wobbled 3-D segment
        t = np.linspace(0, 1, n)[:, None]; q = a + (b - a) * t; return q + amp * rg.standard_normal(q.shape) * np.sin(np.pi * t)
    THREADS = []
    for v in np.arange(0, RM + 1e-9, 0.1):
        for a, b in (((v, 0, 0), (v, RM, 0)), ((0, v, 0), (RM, v, 0)), ((v, RM, 0), (v, RM, RM)), ((0, RM, v), (RM, RM, v)), ((0, v, 0), (0, v, RM)), ((0, 0, v), (0, RM, v))):
            THREADS.append(wob(np.array(a, float), np.array(b, float)))
    def room():
        ax.clear(); ax.view_init(elev=30, azim=-45); ax.patch.set_alpha(0)
        for a in (ax.xaxis, ax.yaxis, ax.zaxis): a.pane.fill = False; a.pane.set_edgecolor('none'); a.line.set_color('none')
        ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([]); ax.grid(False)
        for q in THREADS: ax.plot(q[:, 0], q[:, 1], q[:, 2], color=THREAD, lw=0.6, alpha=0.55)
        ax.set_xlim(0, RM); ax.set_ylim(0, RM); ax.set_zlim(0, RM); ax.set_box_aspect((1, 1, 1))
    def stipple_shadow(X, Y, Z, n=3):   # burnt stipple dots along a shadow path
        k = len(X); idx = rg.integers(0, k, n * k) if k else []
        if k: ax.scatter(X[idx] + 0.004 * rg.standard_normal(len(idx)), Y[idx] + 0.004 * rg.standard_normal(len(idx)), Z[idx] + 0.004 * rg.standard_normal(len(idx)), s=2, color=SCORCH, alpha=0.25, lw=0)
    def inset(Rm, u):
        ins.clear(); ins.set_facecolor(WOOD); ins.patch.set_alpha(0.95); ins.set_xlim(-2.4, 2.4); ins.set_ylim(-1.7, 2.6); ins.set_aspect('equal'); ins.set_xticks([]); ins.set_yticks([])
        for sp in ins.spines.values(): sp.set_color(SCORCH); sp.set_linewidth(1.2)
        roll, pitch, yaw = euler(Rm); pv = -pitch
        base = np.array([0.1, 0.33]); plane = pv + np.pi / 2; amp = 0.5 * (u['phiL'] + u['phiR']) * 0.55; mid = plane - u['phi0'] * 1.2
        for fr in np.linspace(0, 1, 9):                                                         # wings: soft burnt smudges fading along the sweep
            ang = mid - amp / 2 + amp * fr; ctr = base + 0.75 * np.array([np.cos(ang), np.sin(ang)])
            for sc, al in ((1.0, 0.07), (0.75, 0.09), (0.5, 0.12)):
                ins.add_patch(Ellipse(ctr, 1.5 * sc, 0.55 * sc, angle=np.rad2deg(ang), facecolor=SCORCH, edgecolor='none', alpha=al * (0.4 + 0.6 * fr)))
        ang = mid + amp / 2; ctr = base + 0.75 * np.array([np.cos(ang), np.sin(ang)])
        ins.add_patch(Ellipse(ctr, 1.5, 0.5, angle=np.rad2deg(ang), facecolor='none', edgecolor=BURN, lw=0.9, alpha=0.7))   # leading wing outline
        ins.add_patch(Ellipse((0, 0), 2.4, 0.78, angle=np.rad2deg(pv), facecolor=WOOD, edgecolor=BURN, lw=1.6))             # body outline
        n = 140; a_, b_ = rg.random(n) * 2 * np.pi, np.sqrt(rg.random(n)); ex, ey = 1.15 * b_ * np.cos(a_), 0.36 * b_ * np.sin(a_)
        keep = ey < -0.05 + 0.25 * rg.random(n)                                                  # stipple shading on the underside
        R2d = np.array([[np.cos(pv), -np.sin(pv)], [np.sin(pv), np.cos(pv)]]); st = (R2d @ np.stack([ex[keep], ey[keep]])).T
        ins.scatter(st[:, 0], st[:, 1], s=1.5, color=BURN, alpha=0.8, lw=0)
        hx, hy = 1.3 * np.cos(pv), 1.3 * np.sin(pv) + 0.05; ins.add_patch(Ellipse((hx, hy), 0.62, 0.56, facecolor=BURN, edgecolor=BURN))   # head
        for k in range(2): ins.scatter([hx + 0.12 + 0.1 * k], [hy + 0.08], s=6, color=WOOD, lw=0)                                   # eye glints
        for lx in (-0.45, 0.0, 0.45):                                                            # legs as outlined tubes
            for off in (-0.03, 0.03): ins.plot([lx + off, lx - 0.15 + off, lx - 0.32 + off], [-0.3, -0.75, -0.95], color=BURN, lw=0.8)
        ins.text(-2.3, 2.5, 'close up', fontsize=8, color=BURN, va='top', family='serif', style='italic')
        ins.text(-2.3, -1.6, f"stroke L {np.rad2deg(u['phiL']):.0f}°  R {np.rad2deg(u['phiR']):.0f}°   pitch {np.rad2deg(pitch):+.0f}°", fontsize=6.5, color=BURN, family='serif')
    def draw(i):
        room(); t, p, Rm, u = tr[i]; k = i + 1; Q = P[:k]
        ax.plot(Q[:, 0], Q[:, 1], Q[:, 2], color=BURN, lw=1.7, alpha=0.9); ax.plot(Q[:, 0], Q[:, 1], Q[:, 2], color=SCORCH, lw=4.5, alpha=0.08)   # burnt line with a soft halo
        stipple_shadow(Q[:, 0], Q[:, 1], 0 * Q[:, 2]); stipple_shadow(Q[:, 0], RM + 0 * Q[:, 1], Q[:, 2], 2); stipple_shadow(0 * Q[:, 0], Q[:, 1], Q[:, 2], 2)
        ax.plot([p[0], p[0]], [p[1], p[1]], [0, p[2]], color=SCORCH, lw=0.6, ls=(0, (1, 3)), alpha=0.7)
        ax.scatter([p[0]], [p[1]], [p[2]], s=70, color=BURN); ax.scatter([p[0]], [p[1]], [p[2]], s=260, color=SCORCH, alpha=0.12, lw=0)
        for t0, tgt in plan:
            if t >= t0: cur = tgt
        ax.scatter([cur[0]], [cur[1]], [cur[2]], s=45, marker='x', color=SCORCH, alpha=0.7)
        inset(Rm, u); fig.texts.clear()
        fig.text(0.03, 0.965, f'{t:3.1f} s   hand-written controller, no learning yet: take off, hover, cross, turn, land   (x = current goal)', fontsize=8.5, color=BURN, va='top', family='serif', style='italic')
    FuncAnimation(fig, draw, frames=len(tr)).save(out, writer=PillowWriter(fps=25), dpi=75); plt.close(fig); print(out)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'show': show()
