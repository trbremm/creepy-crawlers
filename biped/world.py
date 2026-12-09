"""Planar biped world for the biped schools (log 2026-12-09). MuJoCo, the Walker2d body of the 12-01 attempt (same masses, lengths,
gear 100, foot friction 1.9, 2 ms physics) with ONE change: the hips can swing forward.

Why the change: in Walker2d-v5 the hip range is -150..0 deg about the -y axis, which only lets a thigh swing BACK from the torso line
(checked: thigh -0.5 rad puts the knee 0.34 m behind the hip). A foot can only land ahead of the body if the torso leans back first.
That is one reason the 12-01 gaits were hops, limps and lunges. Here the hip range is -45..+120 deg (back 45, forward 120).

Angles (all in radians):
  pitch   torso lean, + = leaning forward
  alpha   a thigh's swing angle in the world, + = foot ahead of the hip (alpha = q_hip - pitch)
  q_knee  0 = straight, - = bent;  q_ankle  + = toes up relative to the shank
World: flat floor, a fall = torso height < 0.8 m or |pitch| > 1. Pushes: a horizontal force on the torso for a set time.
Slopes and loads (effort school, log 2026-12-09 effort): a slope is made by TILTING GRAVITY (a planar walker on an incline of angle th
is the same as a flat floor with gravity turned by th), so heights and the fall test stay in the floor's frame. slope may be a number
(radians, + = uphill for a walker going +x) or a function of the body's x (a ramp that starts somewhere). load = extra kg on the torso
(a backpack at the torso's centre). Defaults 0, 0: the old world exactly."""
import os, math
import numpy as np, mujoco
import gymnasium

SRC = os.path.join(os.path.dirname(gymnasium.__file__), 'envs', 'mujoco', 'assets', 'walker2d_v5.xml')
HIP_RANGE = os.environ.get('HIP_RANGE', '-45 120')                                   # 'orig' = Walker2d's own -150 0
DT_PHYS, SKIP = 0.002, int(os.environ.get('SKIP', '1'))                              # brain tick = SKIP x 2 ms (default 2 ms: one adder tick per physics step)
DT = DT_PHYS * SKIP


def xml():
    s = open(SRC).read()
    if HIP_RANGE != 'orig':
        s = s.replace('name="thigh_joint" pos="0 0 0" range="-150 0"', f'name="thigh_joint" pos="0 0 0" range="{HIP_RANGE}"')
        s = s.replace('name="thigh_left_joint" pos="0 0 0" range="-150 0"', f'name="thigh_left_joint" pos="0 0 0" range="{HIP_RANGE}"')
    return s


_MODEL = None


def model():
    global _MODEL, BASE_TORSO
    if _MODEL is None: _MODEL = mujoco.MjModel.from_xml_string(xml()); BASE_TORSO = float(_MODEL.body_mass[1])
    return _MODEL


BASE_TORSO = None


# joint qpos indices: 0 x, 1 z, 2 pitch(rooty), 3 hipR, 4 kneeR, 5 ankleR, 6 hipL, 7 kneeL, 8 ankleL. Actuators: hipR kneeR ankleR hipL kneeL ankleL
HIP, KNEE, ANK = (3, 6), (4, 7), (5, 8)
FOOT_GEOM = (4, 7); FOOT_BODY = (4, 7); FLOOR = 0


class World:
    def __init__(self, seed=0, noise=5e-3, slope=0.0, load=0.0):
        self.m = model(); self.d = mujoco.MjData(self.m); self.rng = np.random.default_rng(seed); self.t = 0.0
        self.m.body_mass[1] = BASE_TORSO + load; mujoco.mj_setConst(self.m, self.d)          # the model is shared: always reset the torso mass
        self.slope = slope; self.th = None; self.set_slope(0.0)
        q = self.m.qpos0.copy()
        q += noise * self.rng.uniform(-1, 1, q.shape); self.d.qpos[:] = q
        self.d.qvel[:] = noise * self.rng.standard_normal(self.m.nv)
        mujoco.mj_forward(self.m, self.d); self.push = None; self.fallen = False

    def set_push(self, t0, force, dur=0.1): self.push = (t0, force, dur)

    def set_slope(self, x):
        th = float(self.slope(x)) if callable(self.slope) else float(self.slope)
        if th != self.th: self.th = th; self.m.opt.gravity[:] = (-9.81 * math.sin(th), 0.0, -9.81 * math.cos(th))

    def step(self, ctrl):
        self.d.ctrl[:] = np.clip(ctrl, -1, 1)
        for _ in range(SKIP):
            f = 0.0
            if self.push is not None and self.push[0] <= self.t < self.push[0] + self.push[2]: f = self.push[1]
            self.d.xfrc_applied[1, 0] = f
            mujoco.mj_step(self.m, self.d); self.t += DT_PHYS
        if callable(self.slope): self.set_slope(self.d.qpos[0])
        z, p = self.d.qpos[1], self.d.qpos[2]
        if z < 0.8 or abs(p) > 1.0: self.fallen = True
        return not self.fallen

    def contacts(self):
        c = [0.0, 0.0]
        for i in range(self.d.ncon):
            g1, g2 = self.d.contact[i].geom1, self.d.contact[i].geom2
            for k in (0, 1):
                if (g1 == FOOT_GEOM[k] and g2 == FLOOR) or (g2 == FOOT_GEOM[k] and g1 == FLOOR): c[k] = 1.0
        return c

    def senses(self):
        d = self.d; q, v = d.qpos, d.qvel
        com = d.subtree_com[1]; mass = self.m.body_subtreemass[1]
        mujoco.mj_subtreeVel(self.m, d); comv = d.subtree_linvel[1]
        ank = [d.xanchor[ANK[0]].copy(), d.xanchor[ANK[1]].copy()]   # ankle joint anchors (joint id = qpos index here)
        pitch, pr = q[2], v[2]
        alpha = np.array([q[HIP[0]] - pitch, q[HIP[1]] - pitch]); alphad = np.array([v[HIP[0]] - pr, v[HIP[1]] - pr])
        return dict(slope=float(self.th), x=float(q[0]), z=float(q[1]), pitch=float(pitch), pitchd=float(pr), comx=float(com[0]), comz=float(com[2]),
                    comv=float(comv[0]), ank=np.array([ank[0][0], ank[1][0]]), alpha=alpha, alphad=alphad,
                    knee=np.array([q[KNEE[0]], q[KNEE[1]]]), kneed=np.array([v[KNEE[0]], v[KNEE[1]]]),
                    ankle=np.array([q[ANK[0]], q[ANK[1]]]), ankled=np.array([v[ANK[0]], v[ANK[1]]]),
                    hip=np.array([q[HIP[0]], q[HIP[1]]]), hipd=np.array([v[HIP[0]], v[HIP[1]]]), touch=np.array(self.contacts()))

    def pose(self):
        """segment end points (x, z) for drawing: torso top/hip, per leg hip-knee-ankle-heel-toe"""
        d = self.d; top = d.xpos[1] + d.xmat[1].reshape(3, 3) @ [0, 0, 0.2]; hip = d.xpos[1] + d.xmat[1].reshape(3, 3) @ [0, 0, -0.2]
        legs = []
        for k, (th, lg, ft) in enumerate(((2, 3, 4), (5, 6, 7))):
            knee = d.xpos[th] + d.xmat[th].reshape(3, 3) @ [0, 0, -0.45]; ankle = d.xpos[lg] + d.xmat[lg].reshape(3, 3) @ [0, 0, -0.25]
            R = d.xmat[ft].reshape(3, 3); toe = d.xpos[ft] + R @ [0.0, 0, 0.1]; heel = d.xpos[ft] + R @ [-0.2, 0, 0.1]   # foot runs from the ankle (heel) 0.2 m forward
            legs.append([knee[[0, 2]], ankle[[0, 2]], heel[[0, 2]], toe[[0, 2]]])
        return top[[0, 2]], hip[[0, 2]], legs
