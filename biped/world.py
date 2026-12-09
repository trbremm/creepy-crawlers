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


ARMS = int(os.environ.get('ARMS', '0'))                                             # 1: two arms on shoulders (owner 12-09: "add arms ... for balance")
ARM_XML = '''
      <body name="arm{n}" pos="0 0 0.17">
        <joint axis="0 -1 0" name="shoulder{n}" pos="0 0 0" range="-180 180" type="hinge" damping="0.2"/>
        <geom contype="0" conaffinity="0" friction="0.9" fromto="0 0 0 0 0 -0.5" name="arm{n}_geom" size="0.035" type="capsule" rgba=".6 .5 .4 1"/>
      </body>'''


# BODY=human (owner 12-09: "why are the proportions so weird" -> "Rebuild with human proportions"): a 1.75 m, 70 kg person from
# Winter's body-segment tables (Biomechanics and Motor Control of Human Movement): segment lengths as fractions of height, masses as
# fractions of body mass. Same joints, names and order as Walker2d (feet are still geoms 4 and 7), so every brain runs unchanged.
# Walker2d: 23.7 kg, legs 0.95 m of a 1.45 m body, a 4 kg torso on 12 kg of legs, heel at the ankle. Human: legs 0.93 of 1.75 m,
# trunk + head 40 kg (+7 kg of arms when ARMS=0), heel 6 cm behind the ankle. Motors scaled for the heavier body (gears below).
BODY = os.environ.get('BODY', 'walker')
H, M = 1.75, 70.0
HU = dict(hip=0.530 * H, knee=0.285 * H, ankle=0.039 * H, shoulder=0.818 * H, head=0.93 * H,
          m_trunk=0.497 * M, m_head=0.081 * M, m_arm=0.050 * M, m_thigh=0.100 * M, m_shank=0.0465 * M, m_foot=0.0145 * M,
          heel=0.06, toe=0.20, arm=0.44 * H, g_hip=300, g_knee=300, g_ankle=200, g_sh=60)
TORSO_Z = (HU['hip'] + HU['shoulder']) / 2 if BODY == 'human' else 1.25
TORSO_HALF = (HU['shoulder'] - HU['hip']) / 2 if BODY == 'human' else 0.2
THIGH_L = HU['hip'] - HU['knee'] if BODY == 'human' else 0.45
SHANK_L = HU['knee'] - HU['ankle'] if BODY == 'human' else 0.5
ARM_L = HU['arm'] if BODY == 'human' else 0.5
FALL_Z = TORSO_Z - 0.45                                                              # same drop as Walker2d's 0.8 m threshold


def human_xml():
    h = HU; m_trunk = h['m_trunk'] + (0 if ARMS else 2 * h['m_arm'])                       # no arms: their mass rides on the trunk
    def leg(n, rgba):
        return f'''
      <body name="thigh{n}" pos="0 0 {-TORSO_HALF:.4f}">
        <joint axis="0 -1 0" name="thigh{n}_joint" pos="0 0 0" range="{HIP_RANGE}" type="hinge"/>
        <geom friction="0.9" fromto="0 0 0 0 0 {-THIGH_L:.4f}" name="thigh{n}_geom" size="0.07" mass="{h['m_thigh']:.3f}" type="capsule" rgba="{rgba}"/>
        <body name="leg{n}" pos="0 0 {-THIGH_L:.4f}">
          <joint axis="0 -1 0" name="leg{n}_joint" pos="0 0 0" range="-150 0" type="hinge"/>
          <geom friction="0.9" fromto="0 0 0 0 0 {-SHANK_L:.4f}" name="leg{n}_geom" size="0.05" mass="{h['m_shank']:.3f}" type="capsule" rgba="{rgba}"/>
          <body name="foot{n}" pos="0 0 {-SHANK_L:.4f}">
            <joint axis="0 -1 0" name="foot{n}_joint" pos="0 0 0" range="-45 45" type="hinge"/>
            <geom friction="1.9" fromto="{-h['heel']:.3f} 0 {0.04 - h['ankle']:.4f} {h['toe']:.3f} 0 {0.04 - h['ankle']:.4f}" name="foot{n}_geom" size="0.04" mass="{h['m_foot']:.3f}" type="capsule" rgba="{rgba}"/>
          </body>
        </body>
      </body>'''
    arm = lambda n: f'''
      <body name="arm{n}" pos="0 0 {TORSO_HALF - 0.03:.4f}">
        <joint axis="0 -1 0" name="shoulder{n}" pos="0 0 0" range="-180 180" type="hinge" damping="0.2"/>
        <geom contype="0" conaffinity="0" fromto="0 0 0 0 0 {-ARM_L:.4f}" name="arm{n}_geom" size="0.04" mass="{h['m_arm']:.3f}" type="capsule" rgba=".6 .5 .4 1"/>
      </body>'''
    head = f'''
      <body name="head" pos="0 0 {h['head'] - TORSO_Z:.4f}">
        <geom contype="0" conaffinity="0" name="head_geom" size="0.1" mass="{h['m_head']:.3f}" type="sphere"/>
      </body>'''
    acts = ''.join(f'    <motor ctrllimited="true" ctrlrange="-1.0 1.0" gear="{g}" joint="{j}"/>\n' for j, g in
                   (('thigh_joint', h['g_hip']), ('leg_joint', h['g_knee']), ('foot_joint', h['g_ankle']),
                    ('thigh_left_joint', h['g_hip']), ('leg_left_joint', h['g_knee']), ('foot_left_joint', h['g_ankle']))
                   + ((('shoulder', h['g_sh']), ('shoulder_left', h['g_sh'])) if ARMS else ()))
    return f'''<mujoco model="human_biped">
  <compiler angle="degree" inertiafromgeom="true"/>
  <default>
    <joint armature="0.01" damping=".1" limited="true"/>
    <geom conaffinity="0" condim="3" contype="1" density="1000" friction=".7 .1 .1" rgba="0.8 0.6 .4 1"/>
  </default>
  <option integrator="RK4" timestep="0.002"/>
  <worldbody>
    <geom conaffinity="1" condim="3" name="floor" pos="0 0 0" size="40 40 40" type="plane"/>
    <body name="torso" pos="0 0 {TORSO_Z:.4f}">
      <joint armature="0" axis="1 0 0" damping="0" limited="false" name="rootx" pos="0 0 0" stiffness="0" type="slide"/>
      <joint armature="0" axis="0 0 1" damping="0" limited="false" name="rootz" pos="0 0 0" ref="{TORSO_Z:.4f}" stiffness="0" type="slide"/>
      <joint armature="0" axis="0 1 0" damping="0" limited="false" name="rooty" pos="0 0 0" stiffness="0" type="hinge"/>
      <geom friction="0.9" name="torso_geom" size="0.12 {TORSO_HALF - 0.12:.4f}" mass="{m_trunk:.3f}" type="capsule"/>{leg('', '0.8 0.6 .4 1')}{leg('_left', '.7 .3 .6 1')}{head}{arm('') + arm('_left') if ARMS else ''}
    </body>
  </worldbody>
  <actuator>
{acts}  </actuator>
</mujoco>'''


def xml():
    if BODY == 'human': return human_xml()
    s = open(SRC).read()
    if ARMS:
        s = s.replace('    </body>\n  </worldbody>', ARM_XML.format(n='') + ARM_XML.format(n='_left') + '\n    </body>\n  </worldbody>')   # after the legs: leg indices unchanged
        s = s.replace('  </actuator>', '    <motor ctrllimited="true" ctrlrange="-1.0 1.0" gear="40" joint="shoulder"/>\n    <motor ctrllimited="true" ctrlrange="-1.0 1.0" gear="40" joint="shoulder_left"/>\n  </actuator>')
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
        c = np.zeros(self.m.nu); c[:len(ctrl)] = ctrl                         # brains without arms leave the shoulders limp
        self.d.ctrl[:] = np.clip(c, -1, 1)
        for _ in range(SKIP):
            f = 0.0
            if self.push is not None and self.push[0] <= self.t < self.push[0] + self.push[2]: f = self.push[1]
            self.d.xfrc_applied[1, 0] = f
            mujoco.mj_step(self.m, self.d); self.t += DT_PHYS
        if callable(self.slope): self.set_slope(self.d.qpos[0])
        z, p = self.d.qpos[1], self.d.qpos[2]
        if z < FALL_Z or abs(p) > 1.0: self.fallen = True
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
        arm = dict()
        if ARMS: arm = dict(sh=np.array([q[9], q[10]]), shd=np.array([v[9], v[10]]))
        return dict(**arm, slope=float(self.th), x=float(q[0]), z=float(q[1]), pitch=float(pitch), pitchd=float(pr), comx=float(com[0]), comz=float(com[2]),
                    comv=float(comv[0]), ank=np.array([ank[0][0], ank[1][0]]), alpha=alpha, alphad=alphad,
                    knee=np.array([q[KNEE[0]], q[KNEE[1]]]), kneed=np.array([v[KNEE[0]], v[KNEE[1]]]),
                    ankle=np.array([q[ANK[0]], q[ANK[1]]]), ankled=np.array([v[ANK[0]], v[ANK[1]]]),
                    hip=np.array([q[HIP[0]], q[HIP[1]]]), hipd=np.array([v[HIP[0]], v[HIP[1]]]), touch=np.array(self.contacts()))

    def pose(self):
        """segment end points (x, z) for drawing: torso top/hip, per leg hip-knee-ankle-heel-toe"""
        d = self.d; top = d.xpos[1] + d.xmat[1].reshape(3, 3) @ [0, 0, TORSO_HALF]; hip = d.xpos[1] + d.xmat[1].reshape(3, 3) @ [0, 0, -TORSO_HALF]
        legs = []
        for k, (th, lg, ft) in enumerate(((2, 3, 4), (5, 6, 7))):
            if BODY == 'human':
                knee = d.xpos[lg].copy(); ankle = d.xpos[ft].copy(); R = d.xmat[ft].reshape(3, 3)
                fz = 0.04 - HU['ankle']; toe = d.xpos[ft] + R @ [HU['toe'], 0, fz]; heel = d.xpos[ft] + R @ [-HU['heel'], 0, fz]
            else:
                knee = d.xpos[th] + d.xmat[th].reshape(3, 3) @ [0, 0, -0.45]; ankle = d.xpos[lg] + d.xmat[lg].reshape(3, 3) @ [0, 0, -0.25]
                R = d.xmat[ft].reshape(3, 3); toe = d.xpos[ft] + R @ [0.0, 0, 0.1]; heel = d.xpos[ft] + R @ [-0.2, 0, 0.1]   # foot runs from the ankle (heel) 0.2 m forward
            legs.append([knee[[0, 2]], ankle[[0, 2]], heel[[0, 2]], toe[[0, 2]]])
        arms = []
        if ARMS:
            for name in ('arm', 'arm_left'):
                bid = mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_BODY, name); R = d.xmat[bid].reshape(3, 3)
                arms.append([d.xpos[bid][[0, 2]], (d.xpos[bid] + R @ [0, 0, -ARM_L])[[0, 2]]])
        self.arms_pose = arms
        return top[[0, 2]], hip[[0, 2]], legs
