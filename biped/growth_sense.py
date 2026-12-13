"""A learned body sense for the growing human: where is my weight over each foot?

Replaces the support scaffold's ideal centre-of-mass input (growth_support.ideal_rel)
with a plain linear map from felt joint angles (and, by its derivative, joint rates)
to the COM offset over each foot, in body units (hip heights L).

How it is learned (the teacher is a reference, not used at run time):
  * the toddler practises on two feet: the scaffold sways it side to side while slow
    random wiggles move every joint (arms, trunk, neck, legs);
  * while both soles carry weight, the centre of pressure under the feet is where the
    weight is, on average over the sway (it differs from the COM projection only by
    the COM's acceleration, which averages out);
  * a normalised least-mean-squares rule nudges the map toward that teacher every tick.

Live tuning by surprise (BOLT's rule, log 2026-12-12 20:28): on two feet the body keeps
comparing its sense with the pressure it feels; while the low-passed mismatch exceeds a
threshold, learning is open, otherwise the map is frozen.

Run-time inputs of the sense: joint angles and rates, sole loads (for which foot is
stationary). Still scaffolds: body size constants read at birth (L, COM height), pelvis
tilt and sole loads in the support itself.

    python biped/growth_sense.py practice --lifts --g 0 --seed 1 --T 600 --gains biped/results/growth_toddler_s1.json \
        --out biped/results/sense_toddler_lifts_s1.json
    python biped/growth_sense.py eval --lifts --seed 1 --map biped/results/sense_toddler_lifts_s1.json \
        --gains biped/results/growth_toddler_s1.json --out biped/results/sense_eval_lifts_s1.json
"""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .growth_support import Support, episode, ideal_rel, params_from
    from .human_walk import diagnostic_sole_loads
    from .spatial_body import SpatialBody
else:
    from growth_support import Support, episode, ideal_rel, params_from
    from human_walk import diagnostic_sole_loads
    from spatial_body import SpatialBody

SIDES = ('left', 'right')
OUT = ('dy_left', 'dx_left', 'dy_right', 'dx_right')


def tilt(body):
    """Pelvis roll and pitch against gravity (still the ideal pelvis frame; Part 3 = vestibular)."""
    R = body.data.xmat[1].reshape(3, 3)
    return [float(np.arctan2(R[2, 1], R[2, 2])), float(-np.arcsin(R[2, 0]))]


VEL = 'ideal'  # COM velocity source: 'ideal' (scaffold), 'washout' or 'rates' (both fail in the loop)
TILT = True  # pelvis tilt among the features (False: joint angles only, flat feet assumed)


def features(body):
    a = body.angles()
    return np.array([a[j] for j in body.joints] + (tilt(body) if TILT else [0.0, 0.0]) + [1.0])


def rates(body):
    r = body.velocities()
    om = body.data.qvel[3:5] if TILT else (0.0, 0.0)
    return np.array([r[j] for j in body.joints] + [float(om[0]), float(om[1])] + [0.0])


def foot_frame(body, xy, s):
    """World point (x, y) as (lateral, fore-aft) offset from foot s, in the sole's own frame
    (what a pressure map on the sole would report): origin at the foot body in y and the
    mid-foot in x, axes turned by the foot's yaw."""
    m, d = body.model, body.data
    fid = m.body(f'{s}_foot').id
    f = d.xpos[fid]
    ref = np.array([.5 * d.geom_xpos[body.feet[s]][0] + .5 * f[0], f[1]])
    Rf = d.xmat[fid].reshape(3, 3)
    yaw = np.arctan2(Rf[1, 0], Rf[0, 0])
    c, sn = np.cos(yaw), np.sin(yaw)
    v = np.asarray(xy) - ref
    return [float(-sn * v[0] + c * v[1]), float(c * v[0] + sn * v[1])]


def true_rel(body):
    """Ideal COM over each foot in the sole frames (for scoring the sense only)."""
    com = body.data.subtree_com[1][:2]
    return np.array(foot_frame(body, com, 'left') + foot_frame(body, com, 'right'))


def sole_pressures(body):
    """What each sole feels: its load (N) and its own pressure centre in its own frame (lateral, fore-aft)."""
    m, d = body.model, body.data
    sides = {geom: s for s, geom in body.feet.items()}
    load = dict.fromkeys(SIDES, 0.0)
    P = {s: np.zeros(2) for s in SIDES}
    wrench = np.empty(6)
    for i, c in enumerate(d.contact[:d.ncon]):
        if c.efc_address < 0:
            continue
        for geom in (c.geom1, c.geom2):
            if geom in sides:
                mujoco.mj_contactForce(m, d, i, wrench)
                fn = max(0.0, float(wrench[0]))
                load[sides[geom]] += fn
                P[sides[geom]] += fn * c.pos[:2]
    cop = {s: (np.array(foot_frame(body, P[s] / load[s], s)) if load[s] > 0 else np.zeros(2)) for s in SIDES}
    return load, cop


def pressure_teacher(body, W):
    """Centre of pressure under the loaded soles, as an offset over each foot (reference only).
    On one foot this is the pressure map of that sole alone."""
    m, d = body.model, body.data
    sides = {geom: s for s, geom in body.feet.items()}
    F, P, load = 0.0, np.zeros(2), dict.fromkeys(SIDES, 0.0)
    wrench = np.empty(6)
    for i, c in enumerate(d.contact[:d.ncon]):
        if c.efc_address < 0:
            continue
        for geom in (c.geom1, c.geom2):
            if geom in sides:
                mujoco.mj_contactForce(m, d, i, wrench)
                fn = max(0.0, float(wrench[0]))
                F += fn
                P += fn * c.pos[:2]
                load[sides[geom]] += fn
    if F < .8 * W:
        return None
    cop = P / F
    return np.array(foot_frame(body, cop, 'left') + foot_frame(body, cop, 'right'))


class BodySense:
    """Linear map: felt joint angles -> COM offset over each foot (body units)."""

    def __init__(self, n, Wmap=None, mu=0.002, open_at=0.3, tau_T=4.0, rule='rls', memory_T=1e9):
        self.Wm = np.zeros((len(OUT), n)) if Wmap is None else np.array(Wmap, float)
        self.mu, self.open_at, self.tau_T = mu, open_at, tau_T
        # rule 'lms': normalised LMS; 'rls': recursive least squares with a forgetting time memory_T
        self.rule, self.memory_T = rule, memory_T
        self.vel, self.vel_tau, self.y_lp = VEL, 0.1, None
        self.slow_T, self.mix_T = 0.5, 2.0
        self.bias_T, self.acc_lp = None, None  # lipm: optional removal of the felt push's slow mean  # lipm: smoothing of the position check, and how fast it corrects
        self.vfoot = 'heavy'  # velocity over the most loaded sole ('share': load-weighted mix)
        self.P = np.eye(n) * (1.0 if Wmap is None else 0.01)
        self.mismatch = None  # low-passed relative error on two feet
        self.updates = 0

    def bind(self, body):
        m, d = body.model, body.data
        mujoco.mj_forward(m, d)
        mujoco.mj_subtreeVel(m, d)
        self.body = body
        self.L = float(d.xpos[m.body('pelvis').id][2] - d.xpos[m.body('left_foot').id][2])
        self.h0 = float(d.subtree_com[1][2] - d.xpos[m.body('left_foot').id][2])
        self.W = float(m.body_subtreemass[1] * -m.opt.gravity[2])
        self.T = np.sqrt(self.L / 9.81)
        self.dt = m.opt.timestep
        return self

    def predict(self, body):
        return self.Wm @ features(body)

    def rel(self, body):
        y = self.predict(body) * self.L
        if self.vel == 'lipm':
            # The weight runs away from where the feet press: a = g/h (COM - pressure centre), with
            # COM - pressure centre = sum over soles of load share x (sensed weight offset - that sole's own
            # pressure centre). Integrated, and pulled slowly toward the smoothed change of the sensed position.
            load, cop = sole_pressures(body)
            tot = sum(load.values())
            if self.y_lp is None:
                self.y_lp, self.v_hat = y.copy(), np.zeros(2)
            a_w = 1 - np.exp(-self.dt / (self.slow_T * self.T))
            y_old = self.y_lp.copy()
            self.y_lp += a_w * (y - self.y_lp)
            v_slow = np.zeros(2)
            acc = np.zeros(2)
            for k, sd in enumerate(SIDES):
                w = load[sd] / tot if tot > .05 * self.W else .5
                off = np.array([y[2 * k + 1], y[2 * k]]) - np.array([cop[sd][1], cop[sd][0]]) * (tot > .05 * self.W)
                acc += w * off * 9.81 / self.h0 * (tot > .05 * self.W)
                v_slow += w * (np.array([self.y_lp[2 * k + 1], self.y_lp[2 * k]]) - [y_old[2 * k + 1], y_old[2 * k]]) / self.dt
            if self.bias_T:  # the weight cannot accelerate one way for long: remove the slow mean of the felt push
                if self.acc_lp is None:
                    self.acc_lp = acc.copy()
                self.acc_lp += (1 - np.exp(-self.dt / (self.bias_T * self.T))) * (acc - self.acc_lp)
                acc = acc - self.acc_lp
            self.v_hat += self.dt * (acc + (v_slow - self.v_hat) / (self.mix_T * self.T))
            yd = np.array([self.v_hat[1], self.v_hat[0], self.v_hat[1], self.v_hat[0]])
        elif self.vel == 'ideal':  # remaining scaffold: COM velocity (log 2026-12-13: sensed velocity fails)
            mujoco.mj_subtreeVel(body.model, body.data)
            v = body.data.subtree_linvel[1]
            yd = np.array([v[1], v[0], v[1], v[0]])
        elif self.vel == 'rates':
            yd = self.Wm @ rates(body) * self.L
        else:  # washout: velocity = (sense - its own low-passed copy) / tau; smooth, lags ~tau
            if self.y_lp is None:
                self.y_lp = y.copy()
            a = 1 - np.exp(-self.dt / (self.vel_tau * self.T))
            self.y_lp += a * (y - self.y_lp)
            yd = (y - self.y_lp) / (self.vel_tau * self.T)
        loads = diagnostic_sole_loads(body)
        tot = sum(loads.values())
        if tot < .05 * self.W:
            loads, tot = {'left': 1.0, 'right': 1.0}, 2.0
        rel = {'dy': {}, 'dx': {}, 'h': {}, 'v': np.zeros(2)}
        heavy = max(SIDES, key=lambda s: loads[s])
        for k, s in enumerate(SIDES):
            rel['dy'][s], rel['dx'][s], rel['h'][s] = float(y[2 * k]), float(y[2 * k + 1]), self.h0
            w = loads[s] / tot if self.vfoot == 'share' else float(s == heavy)
            rel['v'] += w * np.array([yd[2 * k + 1], yd[2 * k]])
        return rel

    def learn(self, body, force_open=False, w=1.0):
        """One tick of live tuning on two feet. Returns the teacher (body units) or None.
        w in [0, 1]: how far this tick's teacher is trusted (weighted RLS; w = 1 is the old rule)."""
        if w < 1e-3:
            return None
        t = pressure_teacher(body, self.W)
        if t is None:
            return None
        t = t / self.L
        f = features(body)
        e = t - self.Wm @ f
        rel_err = float(np.linalg.norm(e) / (np.linalg.norm(t) + .02))
        a = 1 - np.exp(-self.dt / (self.tau_T * self.T))
        self.mismatch = rel_err if self.mismatch is None else self.mismatch + a * (rel_err - self.mismatch)
        if not force_open:  # surprise opens learning (plasticity reset), calm closes it
            if not getattr(self, 'opened', False) and self.mismatch > self.open_at:
                self.opened, self.P = True, np.eye(len(f)) * 0.1
                self.opened_at = self.updates
            elif getattr(self, 'opened', False) and self.mismatch < .5 * self.open_at:
                self.opened = False
        if force_open or getattr(self, 'opened', False):
            if self.rule == 'lms':
                self.Wm += self.mu * np.outer(e, f) / (f @ f + 1e-6)
            else:
                lam = 1 - self.dt / (self.memory_T * self.T)
                Pf = self.P @ f
                k = w * Pf / (lam + w * (f @ Pf))
                self.Wm += np.outer(e, k)
                self.P = (self.P - np.outer(k, Pf)) / lam
            self.updates += 1
        return t


def pelvis_tilt_frame(body):
    """Pelvis orientation with its heading (yaw) removed: what a balance organ in the trunk reports
    (still read from the ideal pelvis frame; Part 3 = vestibular). Returns (Rt, yaw)."""
    R = body.data.xmat[1].reshape(3, 3)
    yaw = float(np.arctan2(R[1, 0], R[0, 0]))
    c, sn = np.cos(yaw), np.sin(yaw)
    Rz = np.array([[c, sn, 0], [-sn, c, 0], [0, 0, 1]])  # Rz(-yaw)
    return Rz @ R, yaw


def heading_offset(body, xy, s, yaw):
    """World point (x, y) as (lateral, fore-aft) offset from foot s, in the pelvis heading frame."""
    m, d = body.model, body.data
    fid = m.body(f'{s}_foot').id
    f = d.xpos[fid]
    ref = np.array([.5 * d.geom_xpos[body.feet[s]][0] + .5 * f[0], f[1]])
    v = np.asarray(xy) - ref
    c, sn = np.cos(yaw), np.sin(yaw)
    return [float(-sn * v[0] + c * v[1]), float(c * v[0] + sn * v[1])]


def true_heading(body):
    _, yaw = pelvis_tilt_frame(body)
    com = body.data.subtree_com[1][:2]
    return np.array(heading_offset(body, com, 'left', yaw) + heading_offset(body, com, 'right', yaw))


class SchemaSense(BodySense):
    """Body schema in the trunk frame, turned by the felt tilt.

    For each foot s a linear map W_s (3 x 30) gives the vector from that foot to the COM in the
    pelvis frame from the 29 joint angles (+ bias): u_s = W_s q. The balance organ's tilt Rt turns
    it into the heading frame: offset = Rt u_s. Lateral and fore-aft come from the sole pressure
    teacher; height is the third component (learned through the tilt coupling, h0 until then).
    No flat-foot assumption: the ankle angles enter the chain like every other joint."""

    def __init__(self, n=30, Wmap=None, **kw):
        super().__init__(n, None, **kw)
        self.Ws = np.zeros((2, 3, n)) if Wmap is None else np.array(Wmap, float).reshape(2, 3, n)
        if Wmap is None:
            self.Ws[:, 2, -1] = 1.1  # height prior: COM about 1.1 hip heights above the sole
        self.Ps = np.stack([np.eye(3 * n) * (1.0 if Wmap is None else 0.01)] * 2)
        self.Wm = self.Ws.reshape(2, -1)  # view, for saving

    @staticmethod
    def q(body):
        a = body.angles()
        return np.array([a[j] for j in body.joints] + [1.0])

    def vectors(self, body):
        Rt, _ = pelvis_tilt_frame(body)
        q = self.q(body)
        return Rt, q, np.array([Rt @ (self.Ws[k] @ q) for k in range(2)])  # (2 feet, xyz) in L

    def predict(self, body):
        _, _, u = self.vectors(body)
        return np.array([u[0, 1], u[0, 0], u[1, 1], u[1, 0]])

    def rel(self, body):
        r = super().rel(body)
        _, _, u = self.vectors(body)
        for k, s in enumerate(SIDES):
            r['h'][s] = float(np.clip(u[k, 2], .6, 1.6)) * self.L
        return r

    def learn(self, body, force_open=False):
        m, d = body.model, body.data
        sides = {geom: s for s, geom in body.feet.items()}
        F, P = 0.0, np.zeros(2)
        wrench = np.empty(6)
        for i, c in enumerate(d.contact[:d.ncon]):
            if c.efc_address < 0:
                continue
            for geom in (c.geom1, c.geom2):
                if geom in sides:
                    mujoco.mj_contactForce(m, d, i, wrench)
                    fn = max(0.0, float(wrench[0]))
                    F += fn
                    P += fn * c.pos[:2]
        if F < .8 * self.W:
            return None
        Rt, yaw = pelvis_tilt_frame(body)
        q = self.q(body)
        t = np.array(heading_offset(body, P / F, 'left', yaw) + heading_offset(body, P / F, 'right', yaw)) / self.L
        pred = self.predict(body)
        e_all = t - pred
        rel_err = float(np.linalg.norm(e_all) / (np.linalg.norm(t) + .02))
        a = 1 - np.exp(-self.dt / (self.tau_T * self.T))
        self.mismatch = rel_err if self.mismatch is None else self.mismatch + a * (rel_err - self.mismatch)
        if not force_open:
            if not getattr(self, 'opened', False) and self.mismatch > self.open_at:
                self.opened = True
                self.Ps = np.stack([np.eye(self.Ps.shape[1]) * 0.1] * 2)
            elif getattr(self, 'opened', False) and self.mismatch < .5 * self.open_at:
                self.opened = False
        if force_open or getattr(self, 'opened', False):
            lam = 1 - self.dt / (self.memory_T * self.T)
            for k in range(2):
                for comp, idx in ((1, 2 * k), (0, 2 * k + 1)):  # world-heading y (lateral), x (fore-aft)
                    phi = np.kron(Rt[comp], q)
                    w = self.Ws[k].ravel()
                    e = t[idx] - phi @ w
                    Pf = self.Ps[k] @ phi
                    g = Pf / (lam + phi @ Pf)
                    self.Ws[k] = (w + g * e).reshape(3, -1)
                    self.Ps[k] = (self.Ps[k] - np.outer(g, Pf)) / (lam if comp == 0 else 1.0)
            self.updates += 1
        return t


def wiggle(rng, joints, amp=0.06, n=3, slow=5.0):
    """Slow random wiggles for every joint: a sum of n sines, periods 3-12 T times `slow`."""
    return {j: (rng.uniform(.5, 1, n) * amp / n, rng.uniform(1 / 12, 1 / 3, n) * 2 * np.pi / slow,
                rng.uniform(0, 2 * np.pi, n)) for j in joints}


def lift_cycle(tT, side_flip, amp, period=60.0):
    """Slow practice of the task itself: shift (0-15), lift (15-25), hold (25-35), lower (35-45),
    shift back (45-60) in units of T; sides alternate each cycle. Returns frac, toward, swing, lift amp."""
    k, u = divmod(tT, period)
    swing = ('right', 'left')[(int(k) + side_flip) % 2]
    u = u * 60.0 / period
    if u < 15:
        frac = .5 - .5 * np.cos(np.pi * u / 15)
    elif u < 45:
        frac = 1.0
    else:
        frac = .5 + .5 * np.cos(np.pi * (u - 45) / 15)
    a = amp * float(np.clip(min((u - 15) / 10, (45 - u) / 10), 0, 1))
    return frac, ('left' if swing == 'right' else 'right'), swing, a


def practice(g, seed, T_total, sense=None, p=None, force_open=True, record_every=0.25, lifts=False, get_up=False, learn_tilt=None, gate=None):
    """The toddler on two feet: sway side to side with wiggles; the sense learns from its soles.
    lifts=True: slow practice of shift-lift-lower with the scaffold holding (a parent's hand), so the
    sense also learns from one sole while the other leg is up.
    get_up=True: after a fall the toddler gets up (a fresh body in the stance pose, the same sense) and
    practises on from where the cycle was, until T_total; without it, practice ends at the first fall.
    learn_tilt (degrees): the sense learns only while the pelvis tilts less than this. While the body
    tips, the soles no longer mark where the weight is (log 2026-12-13 06:56).
    gate(body, sense) -> trust in [0, 1] for this tick's teacher (biped/trust.py): a felt cue in place of learn_tilt."""
    rng = np.random.default_rng(seed)
    body = SpatialBody(morphology='human', growth=g)
    if sense is None:
        sense = BodySense(len(body.joints) + 3)
    sense.bind(body)
    ctl = Support(body, p or params_from(np.zeros(9)))
    wig = wiggle(rng, [j for j in body.joints if 'ankle' not in j])
    amps = {}
    sway_T = 5 * rng.uniform(6, 10)  # slow: at an 8 T sway the pressure overshoots the weight by ~60%
    n = int(T_total * ctl.T / ctl.dt)
    hist, errs = [], []
    t_up = 0.0
    pid = body.model.body('pelvis').id
    cos_tilt = np.cos(np.radians(learn_tilt)) if learn_tilt is not None else -1.0
    for i in range(n):
        tT = i * ctl.dt / ctl.T
        if body.fallen():
            hist.append({'T': round(tT, 2), 'fallen': True})
            if not get_up:
                break
            body = SpatialBody(morphology='human', growth=g)
            sense.bind(body)
            ctl = Support(body, p or params_from(np.zeros(9)))
            pid = body.model.body('pelvis').id
            if gate is not None and hasattr(gate, 'reset'):
                gate.reset()
            t_up = tT
        ramp = min(1.0, (tT - t_up) / 2)
        extra = {j: ramp * float(np.sum(A * np.sin(w * tT + ph))) for j, (A, w, ph) in wig.items()}
        if lifts:
            k = int(tT // 60)
            if k not in amps:
                amps[k] = float(rng.uniform(.5, 2.2))
            frac, toward, swing, a = lift_cycle(tT, seed % 2, amps[k])
            for j, c in (('hip_pitch', .3), ('knee', -.6), ('ankle_pitch', .3)):
                extra[f'{swing}_{j}'] = extra.get(f'{swing}_{j}', 0.0) + c * a
        else:
            frac = .6 * ramp * np.sin(2 * np.pi * tT / sway_T)
            toward = 'left' if frac > 0 else 'right'
            frac = abs(frac)
        if learn_tilt is None or body.data.xmat[pid].reshape(3, 3)[2, 2] >= cos_tilt:
            sense.learn(body, force_open, w=1.0 if gate is None else gate(body, sense))
        if i % max(1, int(record_every * ctl.T / ctl.dt)) == 0:
            err = float(np.sqrt(np.mean((sense.predict(body) * sense.L - true_rel(body)) ** 2)) / sense.L)
            errs.append(err)
            if len(errs) % 20 == 1:
                hist.append({'T': round(tT, 2), 'rmse_L': round(err, 5),
                             'mismatch': None if sense.mismatch is None else round(sense.mismatch, 4),
                             'updates': sense.updates})
        body.drive(ctl(frac, toward, extra))
        body.step()
    return sense, hist, errs


def single_stance_error(sense, g, seed, side, p):
    """Sense error against the ideal COM over the support foot during the lift (9-13 T), scaffold driving."""
    errs = []

    def rec(body, tT):
        if 9 <= tT < 13:
            k = SIDES.index('left' if side == 'right' else 'right')
            e = sense.predict(body) * sense.L - true_rel(body)
            errs.append(e[2 * k:2 * k + 2])

    def make(body):
        sense.bind(body)
        return None  # scaffold drives; we only watch the sense

    body_holder = {}

    def rec_bind(body, tT):
        if 'b' not in body_holder:
            body_holder['b'] = make(body)
        rec(body, tT)
    episode(g, p, seed, side, kick=3.0, record=rec_bind, every_T=0.1)
    e = np.array(errs)
    return float(np.sqrt(np.mean(e ** 2)) / sense.L) if len(e) else float('nan')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm', choices=('practice', 'eval', 'grow'))
    ap.add_argument('--g', type=float, default=0.0)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--T', type=float, default=300.0)
    ap.add_argument('--map')
    ap.add_argument('--gains')
    ap.add_argument('--retune_T', type=float, default=40.0)
    ap.add_argument('--tests', type=int, default=8)
    ap.add_argument('--vel', default='ideal', help='COM velocity at test: ideal (scaffold) | lipm (felt pressure)')
    ap.add_argument('--lifts', action='store_true', help='practice includes slow shift-lift-lower cycles')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    global VEL
    VEL = a.vel
    out = Path(a.out)
    if a.arm == 'practice':
        p = json.loads(Path(a.gains).read_text())['params'] if a.gains else None
        sense, hist, errs = practice(a.g, a.seed, a.T, p=p, lifts=a.lifts)
        with out.open('x') as fh:
            json.dump({'g': a.g, 'seed': a.seed, 'T': a.T, 'lifts': a.lifts, 'gains': a.gains, 'rule': 'rls, no forgetting',
                       'features': '29 joint angles + pelvis roll, pitch + bias', 'outputs': OUT, 'map': sense.Wm.tolist(),
                       'final_rmse_L': float(np.mean(errs[-40:])), 'hist': hist}, fh, indent=1)
        print('final rmse (L):', np.mean(errs[-40:]))
        return
    m = json.loads(Path(a.map).read_text())
    p = json.loads(Path(a.gains).read_text())['params']
    seeds = [900000 + i for i in range(a.tests)]
    if a.arm == 'grow':  # grow in steps; each step reopens plasticity and the body practises at its new size
        sense = BodySense(len(m['map'][0]), m['map'])
        rows = []
        for k, g in enumerate((0.25, 0.5, 0.75, 1.0)):
            sense.P = np.eye(sense.P.shape[0]) * 0.1
            sense, rhist, _ = practice(g, 8000 + 10 * a.seed + k, a.retune_T, sense=sense, p=p, force_open=True,
                                       lifts=True)
            Wmap = sense.Wm.copy()
            res = [episode(g, p, s, side, kick=3.0, sense=lambda body, W=Wmap: BodySense(len(W[0]), W).bind(body))
                   for s in seeds for side in SIDES]
            row = {'g': g, 'sense': 'grown', 'n': len(res), 'recovered': sum(r['recovered'] for r in res),
                   'lifted': sum(r['lifted'] for r in res), 'unloaded': sum(r['unloaded'] for r in res),
                   'lift_rmse_L': round(float(np.nanmean([single_stance_error(BodySense(len(Wmap[0]), Wmap), g, s,
                                                                             'right', p) for s in seeds[:4]])), 5),
                   'practice_T': a.retune_T, 'fell_in_practice': bool(rhist and rhist[-1].get('fallen'))}
            rows.append(row)
            print(json.dumps(row), flush=True)
        with out.open('x') as fh:
            json.dump({'map': a.map, 'gains': a.gains, 'vel': a.vel, 'arm': 'grow', 'kick': 3.0, 'test_seeds': seeds,
                       'rows': rows, 'final_map': sense.Wm.tolist()}, fh, indent=1)
        return
    rows = []
    for g in (0.0, 0.5, 1.0):
        retuned, rhist, _ = practice(g, 7000 + a.seed, a.retune_T,
                                     sense=BodySense(len(m['map'][0]), m['map']), p=p, force_open=False,
                                     lifts=a.lifts)
        for name, Wmap in (('ideal', None), ('frozen', m['map']), ('retuned', retuned.Wm.tolist())):
            res = []
            for s in seeds:
                for side in SIDES:
                    mk = None if Wmap is None else (lambda body, W=Wmap: BodySense(len(W[0]), W).bind(body))
                    r = episode(g, p, s, side, kick=3.0, sense=mk)
                    res.append(r)
            row = {'g': g, 'sense': name, 'n': len(res), 'recovered': sum(r['recovered'] for r in res),
                   'lifted': sum(r['lifted'] for r in res), 'unloaded': sum(r['unloaded'] for r in res)}
            if Wmap is not None:
                sense = BodySense(len(Wmap[0]), Wmap)
                row['lift_rmse_L'] = round(float(np.nanmean([single_stance_error(sense, g, s, 'right', p)
                                                          for s in seeds[:4]])), 5)
            if name == 'retuned':
                row['retune_updates'] = retuned.updates
                row['retune_hist'] = rhist[-3:]
            rows.append(row)
            print(json.dumps({k: v for k, v in row.items() if k != 'retune_hist'}), flush=True)
    with out.open('x') as fh:
        json.dump({'map': a.map, 'gains': a.gains, 'vel': a.vel, 'lifts': a.lifts, 'retune_T': a.retune_T, 'kick': 3.0, 'test_seeds': seeds, 'rows': rows}, fh, indent=1)


if __name__ == '__main__':
    main()
