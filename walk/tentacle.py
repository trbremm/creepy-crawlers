"""A tentacle hanging from the ceiling, seen from the side (owner, 2026-12-03: "tentacles fixed on a ceiling, side view, dangling to
gravity ... grab food that passes beneath"; "leverage simple physics engines"). Physics: MuJoCo (pip install mujoco).
  python tentacle.py check        the physics checks (pendulum period, energy, hanging shape, sucker lift, speed) -> results/tentacle_check.json
  python tentacle.py show         writes results/tentacle_show.gif (a short hand-driven curl and grab, no learning)
Body: a chain of N segments (capsules) in the vertical x-z plane, the first one hinged to a fixed base on the ceiling at height BASEZ.
  Segment k (0 = at the ceiling) has length LENGTH / n and radius tapering from R0 to R1; density RHO. Every joint (also the one at the
  ceiling) is a hinge about the y axis, so the whole tentacle moves in the x-z plane: side view, gravity pulls it straight down.
  Joint k: passive bending stiffness STIFF and damping DAMP (both scale with the segment's cross-section, so the tip is softer),
  range +-JMAX; one motor (torque, ctrl in [-1, 1], gear scaling with the cross-section too).
  Suckers: one adhesion actuator per segment (ctrl in [0, 1]); a segment sticks to whatever it touches while its sucker is on.
  Tentacle segments do not collide with each other; they collide with the floor and with food.
Everything is built by `xml(n)` for any number of segments, so a controller made of one shared segment cell can be tried on 8, 16, 24.
Senses per segment (`senses`): bend and bend speed of its joint, its absolute angle from straight down (sin, cos), touch (contact force,
squashed), sucker attached. These are what a shared segment cell will see; nothing is trained in this file."""
import os, sys, json, time
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
LENGTH, R0, R1, RHO, BASEZ = 1.6, 0.05, 0.018, 1000.0, 2.2   # total length is fixed: n segments of LENGTH / n (more segments = finer, not longer)
SEGL = LENGTH / 8
# Strengths are set per joint from the load it carries: hold(k) = torque that holds everything below joint k out horizontally.
# motor gear = GEARK * hold, bending stiffness = STIFFK * hold per rad, damping = DAMPK * hold per rad/s. Sucker force = ADHK * the weight of
# everything from that segment to the tip (so a sucker can carry about ADHK times what hangs from it).
STIFFK, DAMPK, GEARK, ADHK, JMAX = 0.3, 0.25, 1.5, 3.0, 1.2
MUSCTH = float(os.environ.get('MUSCTH', '0.6'))   # 1.2 (2026-12-05): muscles that reach the joint limit, as the motors do
MUSCD = 0.25       # muscle damping per unit activation, x hold (muscles=True)


def seg_mass(r, sl): return RHO * (np.pi * r ** 2 * sl + 4 / 3 * np.pi * r ** 3)


def hold(n, sl=None):
    """(torque to hold the part below each joint horizontal, weight of each segment-to-tip part), straight-line estimate."""
    sl = LENGTH / n if sl is None else sl; m = seg_mass(radii(n), sl); h = np.array([sum(m[j] * 9.81 * (sl * (j - k) + sl / 2) for j in range(k, n)) for k in range(n)])
    return h, np.array([m[k:].sum() * 9.81 for k in range(n)])


def radii(n): return np.linspace(R0, R1, n) if n > 1 else np.array([R0])


def xml(n=8, stiff=STIFFK, damp=DAMPK, gear=GEARK, adh=ADHK, food=None, floor=True, dt=0.002, integrator='implicitfast', limited=True, pedestal=None, ceiling=True, seglen=None, muscles=False, drift=False, wall=None):
    """food = list of (x, z, radius, mass) spheres with a free joint (or None); pedestal = (x, top z) of a fixed post under a ball.
    drift: the food floats (gravity compensated: it drifts and is pushed, it does not fall); wall = x of a fixed vertical wall (plain surface).
    stiff, damp, gear, adh are multiples of each joint's load (see hold). Returns the MJCF string."""
    sl = LENGTH / n if seglen is None else seglen; r = radii(n); s, wt = hold(n, sl)   # implicitfast at 2 ms: 0 of 5 unstable 10 s runs under random torques and suckers for n = 8, 16, 24, 32 (RK4 at 2 ms is not stable with this damping)
    body = ''; close = ''
    for k in range(n):
        rng = f'range="{-JMAX} {JMAX}" limited="true"' if limited else 'limited="false"'
        body += (f'<body name="s{k}" pos="0 0 {0 if k == 0 else -sl}">'
                 f'<joint name="j{k}" type="hinge" axis="0 1 0" {rng} stiffness="{stiff * s[k]:.6g}" damping="{damp * s[k]:.6g}"/>'
                 f'<geom name="g{k}" type="capsule" fromto="0 0 0 0 0 {-sl}" size="{r[k]:.4f}" density="{RHO}" contype="1" conaffinity="2" condim="3" friction="1 0.01 0.001" rgba="0.75 0.35 0.55 1"/>')
        close += '</body>'
    if muscles:     # antagonist pair per joint (equilibrium-point springs): side R pulls towards +MUSCTH, side L towards -MUSCTH, each with
        # stiffness k * activation and damping c * activation. Torque = k MUSCTH (aR - aL) - k (aR + aL) q - c (aR + aL) qdot:
        # the difference bends, the sum stiffens (co-contraction). k MUSCTH = the motor's full torque; c = MUSCD * hold.
        # MUSCTH (0.6 rad) is where each muscle's pull would vanish, so one joint bends at most about 0.6 rad by its own muscles.
        kk = float(os.environ.get('MUSCG', gear)) * s / MUSCTH; cc = MUSCD * s   # MUSCG (2026-12-05 design): muscle strength, x hold (3.0 = double)
        acts = ''.join(f'<general name="mR{k}" joint="j{k}" gear="1" gaintype="affine" gainprm="{kk[k] * MUSCTH:.6g} {-kk[k]:.6g} {-cc[k]:.6g}" biastype="none" ctrlrange="0 1" ctrllimited="true"/>' for k in range(n))
        acts += ''.join(f'<general name="mL{k}" joint="j{k}" gear="-1" gaintype="affine" gainprm="{kk[k] * MUSCTH:.6g} {-kk[k]:.6g} {-cc[k]:.6g}" biastype="none" ctrlrange="0 1" ctrllimited="true"/>' for k in range(n))
    else: acts = ''.join(f'<motor name="m{k}" joint="j{k}" gear="{gear * s[k]:.6g}" ctrlrange="-1 1" ctrllimited="true"/>' for k in range(n))
    acts += ''.join(f'<adhesion name="a{k}" body="s{k}" gain="{adh * wt[k]:.6g}" ctrlrange="0 1"/>' for k in range(n))
    fd = ''
    for i, (x, z, rr, m) in enumerate(food or []):
        fd += f'<body name="f{i}" pos="{x} 0 {z}"{' gravcomp="1"' if drift else ''}><freejoint name="fj{i}"/><geom name="fg{i}" type="sphere" size="{rr}" mass="{m}" contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"/></body>'
    fl = '<geom name="floor" type="plane" size="10 10 0.1" contype="3" conaffinity="3" rgba="0.8 0.8 0.8 1"/>' if floor else ''
    if ceiling: fl += f'<geom name="ceiling" type="box" pos="0 0 {BASEZ + R0 + 0.06}" size="10 10 0.05" contype="2" conaffinity="1" rgba="0.3 0.3 0.3 1"/>'
    if wall is not None: fl += f'<geom name="wall" type="box" pos="{wall} 0 1.2" size="0.05 0.5 1.2" contype="3" conaffinity="3" rgba="0.6 0.6 0.6 1"/>'
    if pedestal is not None: fl += f'<geom name="post" type="box" pos="{pedestal[0]} 0 {pedestal[1] / 2}" size="0.04 0.04 {pedestal[1] / 2}" contype="2" conaffinity="2" rgba="0.5 0.5 0.5 1"/>'
    return f'''<mujoco model="tentacle"><compiler angle="radian"/>
<option timestep="{dt}" gravity="0 0 -9.81" integrator="{integrator}"/>
<worldbody>{fl}<body name="base" pos="0 0 {BASEZ}">{body}{close}</body>{fd}</worldbody>
<actuator>{acts}</actuator>
</mujoco>'''


class Tentacle:
    def __init__(self, n=8, **kw):
        self.n = n; self.na = 2 * n if kw.get('muscles') else n; self.sl = LENGTH / n if kw.get('seglen') is None else kw['seglen']; self.m = mujoco.MjModel.from_xml_string(xml(n, **kw)); self.d = mujoco.MjData(self.m)
        self.gid = np.array([mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_GEOM, f'g{k}') for k in range(n)])
        self.bid = np.array([mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_BODY, f's{k}') for k in range(n)])

    def reset(self, q=None):
        mujoco.mj_resetData(self.m, self.d)
        if q is not None: self.d.qpos[:self.n] = q
        mujoco.mj_forward(self.m, self.d)

    def step(self, torque, suck=None, k=1):
        """torque: n motor commands in [-1, 1], or with muscles=True 2n activations in [0, 1] (all R, then all L)."""
        self.d.ctrl[:self.na] = torque
        if suck is not None: self.d.ctrl[self.na:self.na + self.n] = suck
        for _ in range(k): mujoco.mj_step(self.m, self.d)

    def points(self):
        """x, z of the base, every joint and the tip (n + 1 points)."""
        p = [self.d.xpos[b][[0, 2]] for b in self.bid]; R = self.d.xmat[self.bid[-1]].reshape(3, 3); tip = self.d.xpos[self.bid[-1]] + R @ np.array([0, 0, -self.sl])
        return np.array(p + [tip[[0, 2]]])

    def touch(self):
        f = np.zeros(self.n); c6 = np.zeros(6)
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            for g in (c.geom1, c.geom2):
                j = np.nonzero(self.gid == g)[0]
                if len(j): mujoco.mj_contactForce(self.m, self.d, i, c6); f[j[0]] += abs(c6[0])
        return f

    def senses(self):
        q, v = self.d.qpos[:self.n], self.d.qvel[:self.n]; a = np.cumsum(q)
        return np.stack([q / JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), np.tanh(self.touch() / 5), self.d.ctrl[self.na:self.na + self.n]], 1)

    def energy(self):
        mujoco.mj_energyPos(self.m, self.d); mujoco.mj_energyVel(self.m, self.d); return float(self.d.energy[0] + self.d.energy[1])


# ------------------------------------------------------------------------------------------------------------------------------
def period(xs, dt):
    """mean period from upward zero crossings (linear interpolation)."""
    z = np.nonzero((xs[:-1] < 0) & (xs[1:] >= 0))[0]; t = (z + -xs[z] / (xs[z + 1] - xs[z])) * dt; return float(np.mean(np.diff(t))) if len(t) > 2 else float('nan')


def check():
    out = {}
    Z = dict(stiff=0.0, damp=0.0)
    # 1. one segment = a physical pendulum: a capsule hinged at one end. Small swing period against the formula 2 pi sqrt(I / (m g d)).
    T = Tentacle(1, seglen=0.2, floor=False, dt=0.0005, integrator='RK4', limited=False, **Z); m = T.m.body_mass[T.bid[0]]; I = T.m.body_inertia[T.bid[0]][1]
    dcm = -T.m.body_ipos[T.bid[0]][2]; Ihinge = I + m * dcm ** 2; Tf = 2 * np.pi * np.sqrt(Ihinge / (m * 9.81 * dcm))
    T.reset([0.05]); xs = []
    for _ in range(int(6 / 0.0005)): T.step([0.0]); xs.append(T.d.qpos[0])
    Ts = period(np.array(xs), 0.0005); out['pendulum_1seg'] = dict(mass=float(m), com=float(dcm), T_formula=float(Tf), T_sim=Ts, rel_err=float(abs(Ts - Tf) / Tf))
    # large swing (60 deg): the period must grow by the known series factor
    T.reset([np.pi / 3]); xs = []
    for _ in range(int(8 / 0.0005)): T.step([0.0]); xs.append(T.d.qpos[0])
    th0 = np.pi / 3; fac = 1 + th0 ** 2 / 16 + 11 * th0 ** 4 / 3072 + 173 * th0 ** 6 / 737280; Ts = period(np.array(xs), 0.0005)
    out['pendulum_1seg_60deg'] = dict(T_formula=float(Tf * fac), T_sim=Ts, rel_err=float(abs(Ts - Tf * fac) / (Tf * fac)))
    # energy scale for reading the drift: potential energy released from the bent start to hanging straight
    T = Tentacle(8, floor=False, integrator='RK4', limited=False, **Z); T.reset(np.zeros(8)); eh = T.energy(); T.reset(np.full(8, 0.35)); escale = float(T.energy() - eh); out['energy_scale_J'] = escale
    out['mass_kg'] = float(seg_mass(radii(8), SEGL).sum())
    # 2. energy: an 8-segment chain, no stiffness, no damping, no joint limits, let go from a bent pose: 10 s of chaotic swinging.
    for integ, dt in (('RK4', 0.0005), ('RK4', 0.002), ('implicitfast', 0.002)):
        T = Tentacle(8, floor=False, integrator=integ, dt=dt, limited=False, **Z); T.reset(np.full(8, 0.35)); e0 = T.energy(); es = []
        for _ in range(int(10 / dt)): T.step(np.zeros(8)); es.append(T.energy())
        es = np.array(es)
        out[f'energy_8seg_{integ}_{dt}'] = dict(max_drift_J=float(np.max(np.abs(es - e0))), final_drift_J=float(es[-1] - e0), max_rel=float(np.max(np.abs(es - e0)) / escale))
    # 3. hanging shape with the default stiffness and damping: let go from a bent pose; where is the tip after 1..10 s? The training
    #    integrator (implicitfast, 2 ms) against RK4 at 0.2 ms as the reference.
    hs = {}
    for integ, dt in (('implicitfast', 0.002), ('RK4', 0.0002)):
        T = Tentacle(8, floor=False, integrator=integ, dt=dt); T.reset(np.full(8, 0.3)); h = {}
        for tt_ in (1, 2, 3, 5, 10):
            while T.d.time < tt_ - 1e-9: T.step(np.zeros(8))
            P = T.points(); h[f'{tt_}s'] = dict(tip_x=round(float(P[-1, 0]), 4), tip_z=round(float(P[-1, 1]), 4), max_bend=round(float(np.abs(T.d.qpos[:8]).max()), 4), max_vel=round(float(np.abs(T.d.qvel).max()), 4))
        hs[integ] = h
    out['hang_8seg'] = dict(expect_tip_z=float(BASEZ - 8 * SEGL), **hs)
    # 3b. the training integrator against the reference under random torques (new torques every 0.1 s, 5 s): tip position error.
    def tips(integ, dt, n=8):
        T = Tentacle(n, floor=False, integrator=integ, dt=dt); T.reset(); U = np.random.default_rng(0).uniform(-1, 1, (50, n)); k = int(round(0.1 / dt)); P = []
        for i in range(int(round(5 / dt))):
            T.step(U[(i // k) % 50])
            if i % k == k - 1: P.append(T.points()[-1].copy())
        return np.array(P)
    ref = tips('RK4', 0.0002); a_ = tips('implicitfast', 0.002); e = np.hypot(*(a_ - ref).T)
    out['integrator_vs_reference_8seg'] = dict(tip_err_mean_m=float(e.mean()), tip_err_max_m=float(e.max()), tip_travel_m=float(np.hypot(*np.diff(ref, axis=0).T).sum()))
    # 4. motors: equal torque +1 on every joint -> the tentacle curls; and torque +1 on the upper half only, -1 on the lower half (an S).
    for name, tq in (('curl_all', np.ones(8)), ('s_shape', np.r_[np.ones(4), -np.ones(4)])):
        T = Tentacle(8, floor=False); T.reset()
        for _ in range(int(3 / 0.002)): T.step(tq)
        P = T.points(); out[name] = dict(total_bend_deg=float(np.rad2deg(T.d.qpos[:8].sum())), joint_deg=[round(float(v), 1) for v in np.rad2deg(T.d.qpos[:8])], tip_x=float(P[-1, 0]), tip_z=float(P[-1, 1]), joints_at_limit=int((np.abs(T.d.qpos[:8]) > JMAX - 0.02).sum()))
    # 5. sucker: a ball (0.1 kg, radius 5 cm) rests on a post right under the hanging tip, touching it. Sucker on from 0.5 s; from 1 s the
    #    curl torque rises slowly (0.3 per s, up to 0.6) on every joint. Off: the curling tip leaves the ball behind. On: it should carry it up.
    res = {}
    for suck in (0.0, 1.0):
        n = 8; tipz = BASEZ - n * SEGL - R1; rb = 0.05; zc = tipz - rb + 0.002
        T = Tentacle(n, food=[(0.0, zc, rb, 0.1)], pedestal=(0.0, zc - rb)); T.reset(); hz = []
        for t in range(int(4 / 0.002)):
            s = t * 0.002; T.step(np.full(n, 0.0 if s < 1.0 else min(0.6, 0.3 * (s - 1.0))), np.full(n, suck if s > 0.5 else 0.0)); hz.append(T.d.xpos[-1][2])
        hz = np.array(hz); res[f'sucker_{"on" if suck else "off"}'] = dict(ball_start_z=float(hz[0]), max_lift_m=float(hz.max() - hz[0]), lift_at_2s_m=float(hz[999] - hz[0]), end_z=float(hz[-1]))
    out['sucker_lift'] = res
    # 6. speed: steps per second (one process, one thread) for 8, 16, 24 segments
    sp = {}
    for n in (8, 16, 24, 32):
        T = Tentacle(n); T.reset(); rng = np.random.default_rng(0); t0 = time.time(); k = 5000
        for i in range(k): T.step(rng.uniform(-1, 1, n) if i % 10 == 0 else T.d.ctrl[:n])
        el = time.time() - t0; sp[n] = dict(dt=float(T.m.opt.timestep), steps_per_s=k / el, sim_seconds_per_s=k * T.m.opt.timestep / el)
    out['speed'] = sp
    return out


def show(path=None):
    """hand-driven, no learning: a ball sits on a post under the hanging tip; suckers on at 0.5 s; from 1 s the curl torque rises slowly
    to 0.4 on every joint and stays there. GIF, side view."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    n = 8; tipz = BASEZ - LENGTH - R1; rb = 0.05; zc = tipz - rb + 0.002
    T = Tentacle(n, food=[(0.0, zc, rb, 0.1)], pedestal=(0.0, zc - rb)); T.reset(); fr = []
    for t in range(int(6 / 0.002)):
        s = t * 0.002; T.step(np.full(n, 0.0 if s < 1.0 else min(0.4, 0.3 * (s - 1.0))), np.full(n, 1.0 if s > 0.5 else 0.0))
        if t % 20 == 0: fr.append((T.points().copy(), T.d.xpos[-1][[0, 2]].copy(), s > 0.5, s))
    fig, ax = plt.subplots(figsize=(4.5, 5))
    def draw(i):
        ax.clear(); P, b, su, s = fr[i]; ax.fill_between([-1.8, 1.8], BASEZ + 0.06, BASEZ + 0.2, color='0.3'); ax.plot([-1.8, 1.8], [0, 0], color='0.6')
        ax.add_patch(plt.Rectangle((-0.04, 0), 0.08, zc - rb, color='0.55'))
        for k in range(n): ax.plot(P[k:k + 2, 0], P[k:k + 2, 1], '-', color=(0.75, 0.35, 0.55), lw=2 + 14 * radii(n)[k] / R0 * 0.6, solid_capstyle='round')
        ax.add_patch(plt.Circle(b, rb, color=(0.3, 0.7, 0.3))); ax.set_xlim(-1.8, 1.8); ax.set_ylim(-0.05, BASEZ + 0.2); ax.set_aspect('equal')
        ax.set_title(f't = {s:.1f} s   suckers {"on" if su else "off"}', fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    a = FuncAnimation(fig, draw, frames=len(fr)); path = path or os.path.join(HERE, 'results', 'tentacle_show.gif'); a.save(path, writer=PillowWriter(fps=25)); return path


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'check':
        r = check(); print(json.dumps(r, indent=1)); json.dump(r, open(os.path.join(HERE, 'results', 'tentacle_check.json'), 'w'), indent=1)
    elif cmd == 'show': print(show())
