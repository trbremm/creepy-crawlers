"""Support stand-in for the growing human: shift weight, lift a foot, put it down.

Handwritten scaffold behind the joint-target port (named so it can be replaced):
  * load-referenced servo: each joint's stiffness is kap x the gravity load it
    carries in the neutral pose (growth.load_stiffness); leg joints scale that
    with the felt share of body weight on their sole (low-passed over one T);
  * ideal centre-of-mass feedback: legs tilt (hip + ankle roll) to bring the
    COM a fraction tf of the way over the support foot (Kp, Kd), and ankles
    pitch to keep it over the mid-foot (Kx, Kxd);
  * pelvis levelling: hip roll and pitch follow pelvis tilt (Kr, Krp).
Every gain is dimensionless (body units: W weight, L hip height, T = sqrt(L/g)),
so the same parameter vector runs on every growth stage. Ideal COM, pelvis
orientation and solver sole loads are diagnostic signals, not senses yet.

The PD damping is explicit; it is capped at half the joint's own inertia per
time step so the light toddler foot does not ring numerically at 2 ms.
"""
import mujoco
import numpy as np

if __package__:
    from .growth import body_units, load_stiffness
    from .human_walk import diagnostic_sole_loads, other
    from .spatial_body import SpatialBody
else:
    from growth import body_units, load_stiffness
    from human_walk import diagnostic_sole_loads, other
    from spatial_body import SpatialBody

LEG = ('_ankle_', '_knee', '_hip_')
ADULT_L = 0.9275
BASE = {'kap': 5.0, 'zeta': 0.15, 'Kp': 2.0, 'Kd': 2.0, 'Kx': 2.0, 'Kxd': 2.0,
        'Kr': 2.0, 'Krp': 0.5, 'tf': 0.8}
NAMES = tuple(BASE)


def params_from(theta):
    """Log multipliers -> parameter dict (tf is clipped to a sane range)."""
    p = {k: BASE[k] * float(np.exp(t)) for k, t in zip(NAMES, theta)}
    p['tf'] = float(np.clip(p['tf'], 0.4, 1.1))
    return p


def ideal_rel(body, foot):
    """Ideal COM relative to each foot (diagnostic): lateral offset from the foot body,
    fore-aft offset from the mid-foot (between ankle and sole centre), height over the foot,
    and COM velocity. The scaffold's input; growth_sense.BodySense learns it from felt signals."""
    m, d = body.model, body.data
    mujoco.mj_subtreeVel(m, d)
    com, v = d.subtree_com[1], d.subtree_linvel[1]
    rel = {'dy': {}, 'dx': {}, 'h': {}, 'v': np.array([v[0], v[1]])}
    for s in ('left', 'right'):
        f = d.xpos[foot[s]]
        rel['dy'][s] = float(com[1] - f[1])
        rel['dx'][s] = float(com[0] - (.5 * d.geom_xpos[body.feet[s]][0] + .5 * f[0]))
        rel['h'][s] = float(com[2] - f[2])
    return rel


class Support:
    def __init__(self, body, p, loadgain=True, adders=None, scale=0.5, sense=None):
        self.b, self.p, self.loadgain = body, p, loadgain
        # sense: None = ideal COM relative to each foot (the scaffold); else an object whose
        # .rel(body) returns the same dict from felt signals (biped/growth_sense.py)
        self.sense = sense
        # adders: None = hand arithmetic (the scaffold); else an object with .step(a, b) -> sums,
        # two copies (balance, levelling), as biped/board.py make_adders('exact' | 'part', 2, ...)
        self.adders, self.scale = adders, scale
        m, d = body.model, body.data
        u = body_units(m)
        self.W, self.L, self.T, self.dt = u['weight_n'], u['hip_m'], u['time_s'], m.opt.timestep
        self.G = load_stiffness(m)
        self.ax = {n: m.jnt_axis[j] for n, j in body.joints.items()}
        self.cmax = {n: .5 * float(m.dof_M0[m.jnt_dofadr[j]]) / self.dt for n, j in body.joints.items()}
        self.foot = {s: m.body(f'{s}_foot').id for s in ('left', 'right')}
        self.leg = float(d.xpos[m.body('pelvis').id][2] - d.xpos[self.foot['left']][2])
        self.share = {'left': .5, 'right': .5}

    def __call__(self, lateral_frac, toward, extra=None):
        b, p, m, d = self.b, self.p, self.b.model, self.b.data
        rel = self.sense.rel(b) if self.sense is not None else ideal_rel(b, self.foot)
        loads = diagnostic_sole_loads(b)
        a = 1 - np.exp(-self.dt / self.T)
        for s in loads:
            self.share[s] += a * (loads[s] / self.W - self.share[s])
        dyl, dyr = rel['dy']['left'], rel['dy']['right']
        # lateral target, measured from the COM: midpoint of the feet moved tf*frac toward the support foot
        to_mid = -.5 * (dyl + dyr)
        reach = p['tf'] * lateral_frac * (-rel['dy'][toward] + .5 * (dyl + dyr))
        w = np.array([max(self.share[s], 1e-3) for s in ('left', 'right')])
        w /= w.sum()
        to_xs = -sum(wi * rel['dx'][s] for wi, s in zip(w, ('left', 'right')))
        h = rel['h'][toward]
        v = rel['v']
        R = d.xmat[1].reshape(3, 3)
        roll, pitch = np.arctan2(R[2, 1], R[2, 2]), -np.arcsin(R[2, 0])
        om = d.qvel[3:6]
        # Two arrow sums: balance (lateral, sagittal) and levelling (roll, pitch), each "where" + "how fast".
        a = np.array([[p['Kp'] * (to_mid + reach) / self.leg, p['Kx'] * to_xs / h],
                      [p['Kr'] * roll, p['Krp'] * pitch]])
        bb = np.array([[-p['Kd'] * v[1] * self.T / self.leg, -p['Kxd'] * v[0] * self.T / h],
                       [p['Kr'] * .3 * om[0] * self.T, p['Krp'] * .3 * om[1] * self.T]])
        if self.adders is None:
            sums = a + bb
        else:
            n = getattr(self.adders, 'n', None) or len(getattr(self.adders, 'out', ()))
            if n == 4:  # one law per adder, the other arrow component held at zero (no cross-talk)
                z = np.zeros((4, 2))
                aa, bz = z.copy(), z.copy()
                aa[:, 0], bz[:, 0] = a.ravel(), bb.ravel()
                sums = (np.asarray(self.adders.step(aa * self.scale, bz * self.scale))[:, 0] / self.scale).reshape(2, 2)
            else:
                sums = np.asarray(self.adders.step(a * self.scale, bb * self.scale)) / self.scale
        shift = reach + self.leg * sums[0, 0]
        psi = -np.arcsin(np.clip(shift / self.leg, -.9, .9))
        lean = sums[0, 1]
        level_roll, level_pitch = sums[1]
        t = {}
        for s in ('left', 'right'):
            t[f'{s}_hip_roll'] = (psi + level_roll) / self.ax[f'{s}_hip_roll'][0]
            t[f'{s}_ankle_roll'] = -psi / self.ax[f'{s}_ankle_roll'][0]
            t[f'{s}_ankle_pitch'] = -lean / self.ax[f'{s}_ankle_pitch'][1]
            t[f'{s}_hip_pitch'] = level_pitch / self.ax[f'{s}_hip_pitch'][1]
        for k, val in (extra or {}).items():
            t[k] = t.get(k, 0.0) + val
        ang, rate = b.angles(), b.velocities()
        tq = {}
        for j in b.joints:
            G = self.G[j]
            if self.loadgain and any(x in j for x in LEG):
                G *= max(.3, 2 * self.share['left' if j.startswith('left') else 'right'])
            k = p['kap'] * max(G, .01 * self.W * self.L)
            c = min(p['zeta'] * k * self.T, self.cmax[j])
            tq[j] = k * (t.get(j, 0.0) - ang[j]) - c * rate[j]
        return tq


class RestCalibrated:
    """Sleep probe for frozen adders: before the body moves, feed zero arrows for
    `ticks`, read the resting output, and subtract it from every later sum.
    No weight changes; one offset per adder output (log 2026-12-12 support parts)."""

    def __init__(self, adders, ticks=60):
        self.a = adders
        z = np.zeros_like(np.asarray(adders.out, float))
        for _ in range(ticks):
            rest = np.asarray(adders.step(z, z), float)
        self.offset = rest.copy()
        self.out = z

    def step(self, a, b):
        return np.asarray(self.a.step(a, b), float) - self.offset


def sole_low(body, side):
    geom = body.feet[side]
    vertical = body.data.geom_xmat[geom].reshape(3, 3)[2]
    return float(body.data.geom_xpos[geom, 2] - np.abs(vertical) @ body.model.geom_size[geom])


def perturb(body, L, seed, side, kick=1.0):
    """The 06:27 fixture's velocity perturbation, in body units, mirrored by side."""
    rng = np.random.default_rng(seed)
    sign = 1 if side == 'right' else -1
    v = rng.uniform((-0.035, -0.035, -0.07, -0.07), (0.035, 0.035, 0.07, 0.07)) * [1, sign, sign, 1] * kick
    lin = np.sqrt(L / ADULT_L)
    body.data.qvel[[0, 1]] = v[:2] * lin
    body.data.qvel[[3, 4]] = v[2:] / lin
    mujoco.mj_forward(body.model, body.data)


# Episode in body time T: settle, shift (2-6), hold, lift (8-9 up, 11.5-13 down), shift back (16-20), end 24.
def episode(g, p, seed, side, stance=1.0, amp=2.0, loadgain=True, kick=1.0, record=None, every_T=0.5, adders=None,
            sense=None, scale=0.5):
    body = SpatialBody(morphology='human', growth=g, stance=stance)
    ctl = Support(body, p, loadgain, adders() if adders else None, scale=scale, sense=sense(body) if sense else None)
    perturb(body, ctl.L, seed, side, kick)
    support = other(side)
    T, dt = ctl.T, ctl.dt
    clear, min_swing, fallen_at = -1.0, 9.9, None
    n = int(24 * T / dt)
    for i in range(n):
        tT = i * dt / T
        if record is not None and i % max(1, int(round(every_T * T / dt))) == 0:
            record(body, tT)
        if body.fallen():
            fallen_at = tT
            break
        if tT < 16:
            frac = .5 - .5 * np.cos(np.pi * min(1, max(0, (tT - 2) / 4)))
        else:
            frac = .5 + .5 * np.cos(np.pi * min(1, (tT - 16) / 4))
        extra = None
        if 8 <= tT < 13:
            a = amp * min(1, (tT - 8) / 1, max(0, (13 - tT) / 1.5))
            extra = {f'{side}_hip_pitch': .3 * a, f'{side}_knee': -.6 * a, f'{side}_ankle_pitch': .3 * a}
        if 9 <= tT < 13:
            clear = max(clear, sole_low(body, side))
        if 6 <= tT < 8:
            min_swing = min(min_swing, diagnostic_sole_loads(body)[side] / ctl.W)
        body.drive(ctl(frac, support, extra))
        body.step()
    ok = fallen_at is None
    return {
        'survived_T': 24.0 if ok else round(fallen_at, 3),
        'min_swing_bw': round(min_swing, 4),
        'unloaded': bool(min_swing < 0.20),
        'clearance_L': round(clear / ctl.L, 4),
        'lifted': bool(clear >= 0.05 * ctl.L and (ok or fallen_at > 13)),
        'recovered': bool(ok and all(body.contacts().values())),
    }


def score(r):
    return .25 * (r['survived_T'] / 24) + .25 * r['unloaded'] + .25 * r['lifted'] + .25 * r['recovered']
