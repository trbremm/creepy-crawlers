"""Contact school (pilot, reviewer, 2026-12-06). Owner: "We shouldn't be teaching the hook as a foundation, just touch that receives the
objective" ... "touch enough with enough contact permanence, rewarding contact time".

World: the muscle arm (tentacle.xml, redesigned muscles) hanging in water, no gravity load; one free object (round, square or long,
3-12 cm, 0.1 kg) carried towards the arm by a stream until the first touch, then free (drag only). No eye, no clock, no place on the
arm, no suckers, no teacher. One shared cell per segment senses: its joint angle and speed, the pressure on its two sides, two message
channels from each neighbour and two of its own from the tick before. It sets its two muscles.

Score of an episode (in the arm's own senses): from the moment the object would reach a limp arm until the end,
  half: the share of time in touch, each tick counting min(1, touched skin patches / ENOUGH)   ("touch enough")
  half: the longest unbroken touch as a share of that time, each of its ticks counted the same way   ("contact permanence")

  python tentcontact.py train <seed>        ES on N_TRAIN segments  -> runs/tcontact_<tag>_<seed>.npz, results/contact/train_<tag>_<seed>.json
  python tentcontact.py eval  <seed|limp|stiff|reflex|random> [n]    100 test objects
env: STEP=7 (school 2: a target, bring the object close and let go), STEP=6 (school 1: suckers the cell sets, a tug; TUG, SUCKCOST, NOSUCK, ZEROSUCK, FROMKEY / USEKEY), HINT=1, HALOS / STAGE (thin the layer in stages), HALO=0 (no layer), SELFW, STEP=5 (no teacher: a proximity field round the object, HALO), STEP=4 (lesson 3 + the teacher's showing, LAM0 / FADE0 / FADE1), STEP (1; 2 = arm-wide enough skin, dropped; 3 = per-segment touch, vicinity, own-arm touch), DIAG=1, USE=<tag>, FROM=<tag> (start from that lesson's cell), MORE=1 (carry on an earlier run of this seed for GENS more), N_TRAIN (8), GENS (150), PAIRS (8), OBJ (5), GRIP (0; 1 = sliding friction 3), SUCK (0; 1 = the cell also sets its sucker), TAG, PROCS (2)
"""
import os, sys, re, json, time
os.environ.setdefault('MUSCTH', '2.4'); os.environ.setdefault('MUSCG', '3.0'); os.environ.setdefault('OMP_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); WALK = os.environ.get('WALK', HERE); sys.path.insert(0, WALK)
import numpy as np, mujoco
import tentacle as tt
E = os.environ.get
N_TRAIN, GENS, PAIRS, OBJ, GRIP, SUCK = int(E('N_TRAIN', '8')), int(E('GENS', '150')), int(E('PAIRS', '8')), int(E('OBJ', '5')), E('GRIP', '0') == '1', (E('SUCK', '0') == '1' or int(E('STEP', '1')) >= 6)
SELFW = float(E('SELFW', '1'))      # lesson 5: how much a segment touching its own arm costs, against 1 for a segment at touch
HALO = float(E('HALO', '0.10')); FIELD = E('FIELD', '1' if int(E('STEP', '1')) >= 5 else '0') == '1' and HALO > 0      # lesson 5 (STEP=5, owner 22:47-22:48): round the solid object a touch-through layer HALO m deep, felt as pressure (FIELD) and rewarded
LAM0, FADE0, FADE1 = float(E('LAM0', '1.0')), int(E('FADE0', '80')), int(E('FADE1', '160'))      # lesson 4 (STEP=4): score + LAM0 x closeness to the shown angles, fading
DIAG = E('DIAG', '0') == '1'      # eval only: also measure, of the segments within 10 cm of the object, the share that touches it
MIRROR, SUCKON = E('MIRROR', ''), E('SUCKON', '0') == '1'     # tests without training: MIRROR=touch|muscle, SUCKON=1 (every sucker on all the time; a sucker only acts where something touches)
STEP = int(E('STEP', '1'))        # 3 (owner, 2026-12-06 21:52-21:55): every segment wants its own touch; touch spreads to the vicinity; touching its own arm counts against a segment        # 2: the second lesson, added to the first: half the score is the same measure counted only while enough skin touches
TAG = E('TAG', ('grip' if GRIP else 'hard') + ('_suck' if SUCK else '') + ('' if STEP == 1 else f'_s{STEP}'))
DTT, SUB, ENOUGH = 0.02, 10, 2
T_END = {6: 5.0, 7: 6.0}.get(int(E('STEP', '1')), 4.0)
# school 1 (STEP=6, owner 2026-12-07 00:18-00:20: "teach it to trigger the grab", "let the arm decide"): the cell sets its own suckers; from TUG_AFTER s after the
# first touch a stream tugs the object away with tug_f newtons; the score is still skin on the object over time, minus a small cost for sucking
TUGX = float(E('TUGX', '1'))      # the tug is TUGX x (0.3 to 0.6 N)
TUG, TUG_AFTER, SUCKCOST, NOSUCK = E('TUG', '1' if int(E('STEP', '1')) == 6 else '0') == '1', 1.0, float(E('SUCKCOST', '0.02')), E('NOSUCK', '0') == '1'
NEW = int(os.environ.get('STEP', '1')) >= 3; AIM = int(os.environ.get('STEP', '1')) >= 7      # AIM (school 2): every segment is told where the target lies from the object, in its own frame (2 numbers, appended last)
NIN, HID, NOUT = (17 if AIM else 15 if NEW else 11), 12, 5          # (+ lesson 3: 2 vicinity touch, 2 own-arm touch, appended after the 1) in: q, v, p this side, p other side, 2 from above, 2 from below, 2 own, 1 | out (one side): muscle, 1 up, 1 down, 1 own, sucker
DIM = NIN * HID + HID + HID * NOUT + NOUT


def obj_geom(p, fr):
    c = f'contype="2" conaffinity="1" condim="3" friction="{fr} 0.01 0.001" rgba="0.3 0.7 0.3 1"'; s, rot = p['size'], p['rot']
    if p['shape'] == 0: return f'<geom name="obj" type="cylinder" size="{s:.4f} 0.05" euler="1.5708 0 0" mass="0.1" {c}/>'
    if p['shape'] == 1: return f'<geom name="obj" type="box" size="{s:.4f} 0.05 {s:.4f}" euler="0 {rot:.4f} 0" mass="0.1" {c}/>'
    ux, uz = s * np.cos(rot), -s * np.sin(rot); return f'<geom name="obj" type="capsule" fromto="{-ux:.4f} 0 {-uz:.4f} {ux:.4f} 0 {uz:.4f}" size="{0.5 * s:.4f}" mass="0.1" {c}/>'


def sample_objects(count, seed):
    rng = np.random.default_rng(seed); out = []; r2 = np.random.default_rng(seed + 9_000_000)      # r2: later additions, so the earlier objects stay the same
    for _ in range(count):
        side = 1 if rng.random() < 0.5 else -1; d0 = float(rng.uniform(0.25, 0.4)); v = float(rng.uniform(0.3, 0.5))
        out.append(dict(shape=int(rng.integers(3)), size=float(rng.uniform(0.03, 0.12)), rot=float(rng.uniform(0, np.pi)), side=side, d0=d0, v=v,
                        u=float(rng.uniform(0.3, 0.95)), vz=float(rng.uniform(-0.1, 0.1)), tug_f=float(r2.uniform(0.3, 0.6)), tug_a=float(r2.uniform(-1.0, 1.0)), tgt_r=float(r2.uniform(0.5, 1.2)), tgt_a=float(r2.uniform(-1.2, 1.2))))
    return out


NB, BLOBK, BLOBD = 6, float(E('BLOBK', '25')), 1.0      # an amorphous object: NB soft beads round a small core, each on its own springs (N/m)


def blob_xml(p, fr):
    """a squishy blob of about the object's size: a small core and NB beads that give where they are pressed (owner, 2026-12-06 22:45)"""
    s = p['size']; c = f'contype="2" conaffinity="1" condim="3" friction="{fr} 0.01 0.001" rgba="0.3 0.7 0.3 1"'
    x = f'<geom name="obj" type="sphere" size="{0.4 * s:.4f}" mass="0.04" {c}/>'
    for i in range(NB):
        a = 2 * np.pi * i / NB + p['rot']; bx, bz = 0.65 * s * np.cos(a), 0.65 * s * np.sin(a); jr = f'range="{-0.6 * s:.4f} {0.6 * s:.4f}" limited="true" stiffness="{BLOBK}" damping="{BLOBD}"'
        x += f'<body name="bead{i}" pos="{bx:.4f} 0 {bz:.4f}" gravcomp="1"><joint type="slide" axis="1 0 0" {jr}/><joint type="slide" axis="0 0 1" {jr}/><geom name="ob{i}" type="sphere" size="{0.45 * s:.4f}" mass="0.01" {c}/></body>'
    return x


class World:
    def __init__(self, n, p, grip=GRIP):
        self.n, self.p = n, p; fr = 3 if grip else 1; blob = bool(p.get('blob'))
        x = tt.xml(n, muscles=True, floor=False, ceiling=False).replace('integrator="implicitfast"/>', 'integrator="implicitfast" density="1000" viscosity="0.0009"/>')
        x = re.sub(r'<body name="(s\d+)" pos', r'<body name="\1" gravcomp="1" pos', x)
        if grip: x = x.replace('friction="1 0.01 0.001"', 'friction="3 0.01 0.001"')
        if NEW:      # the arm is solid to itself, except for segments within 20 cm of each other along the arm (on fine arms those overlap at rest)
            x = x.replace('contype="1" conaffinity="2"', 'contype="1" conaffinity="3"'); far = int(np.ceil(0.2 / (tt.LENGTH / n) - 1e-9))
            x = x.replace('<actuator>', '<contact>' + ''.join(f'<exclude body1="s{i}" body2="s{j}"/>' for i in range(n) for j in range(i + 2, min(n, i + far + 1))) + '</contact><actuator>')
        ox, oz = p['side'] * p['d0'], tt.BASEZ - p['u'] * tt.LENGTH
        x = x.replace('</worldbody>', f'<body name="obj" pos="{ox:.4f} 0 {oz:.4f}" gravcomp="1"><joint name="oj" type="free" damping="0.6"/>{blob_xml(p, fr) if blob else obj_geom(p, fr)}</body></worldbody>')
        self.m = m = mujoco.MjModel.from_xml_string(x); self.d = d = mujoco.MjData(m)
        self.bid = np.array([mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f's{k}') for k in range(n)]); self.gidx = {mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, f'g{k}'): k for k in range(n)}
        self.ob = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'obj'); self.og = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, 'obj')
        self.ogs = {self.og} | ({mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, f'ob{i}') for i in range(NB)} if blob else set())
        self.beads = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f'bead{i}') for i in range(NB)] if blob else []
        j = m.body_jntadr[self.ob]; self.qa, self.va = m.jnt_qposadr[j], m.jnt_dofadr[j]; self.touched = False; self.c6 = np.zeros(6); self.selfp = np.zeros((n, 2)); self.vic = np.zeros((n, 2)); self.nself = 0; self.tsegs = []; self.k0 = None; self.field = np.zeros((n, 2)); self.tick = 0; self.t_touch = None; self.tgt = np.array([p.get('tgt_r', 1.0) * np.sin(p.get('tgt_a', 0.0)), tt.BASEZ - p.get('tgt_r', 1.0) * np.cos(p.get('tgt_a', 0.0))]); self.aim = np.zeros((n, 2)); self.suck = np.zeros(n); self.tug_on = False; self.x_tug = None
        k = np.arange(n); self.V = 0.5 ** (np.abs(k[:, None] - k[None, :]) * (tt.LENGTH / n) / 0.2); np.fill_diagonal(self.V, 0.0)      # touch spreads along the arm, halving every 20 cm
        self.vel = np.array([-p['side'] * p['v'], 0.0, p['vz']]); self.t_arr = int(round((p['d0'] - 0.05) / p['v'] / DTT)); mujoco.mj_forward(m, d)

    def step(self, aR, aL, suck=None):
        m, d, n = self.m, self.d, self.n; d.ctrl[:n] = aR; d.ctrl[n:2 * n] = aL; d.ctrl[2 * n:3 * n] = 0 if suck is None else suck; self.suck = np.zeros(n) if suck is None else np.asarray(suck, float); self.tick += 1
        if TUG and self.t_touch is not None and self.tick - self.t_touch >= int(TUG_AFTER / DTT):      # the stream tugs the object back the way it came, give or take tug_a
            p = self.p; d.xfrc_applied[self.ob, :3] = TUGX * p.get('tug_f', 0.0) * np.array([p['side'] * np.cos(p.get('tug_a', 0.0)), 0.0, np.sin(p.get('tug_a', 0.0))])
            if not self.tug_on: self.tug_on = True; self.x_tug = d.xpos[self.ob].copy()
        for _ in range(SUB):
            if not self.touched: d.qvel[self.va:self.va + 3] = self.vel       # the stream carries it until the first touch
            d.qpos[self.qa + 1] = 0.0; d.qvel[self.va + 1] = 0.0; d.qvel[self.va + 3] = 0.0; d.qvel[self.va + 5] = 0.0   # the object stays in the arm's plane
            mujoco.mj_step(m, d)
        pres = np.zeros((n, 2)); patches = set(); selfp = np.zeros((n, 2)); selfs = set()
        for i in range(d.ncon):
            c = d.contact[i]
            for me, other in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if me in self.gidx and (other in self.ogs or other in self.gidx):
                    k = self.gidx[me]; b = self.bid[k]; loc = d.xmat[b].reshape(3, 3).T @ (c.pos - d.xpos[b]); s = 0 if loc[0] > 0 else 1
                    mujoco.mj_contactForce(m, d, i, self.c6)
                    if other in self.ogs: pres[k, s] += abs(self.c6[0]); patches.add((k, s))
                    else: selfp[k, s] += abs(self.c6[0]); selfs.add(k)
        if patches:
            self.touched = True
            if self.t_touch is None: self.t_touch = self.tick
        if AIM:      # target minus object, turned into every segment's own frame: (towards side 0, along the segment), squashed at half a metre
            dv = self.tgt - d.xpos[self.ob][[0, 2]]; R = d.xmat[self.bid].reshape(n, 3, 3); self.aim = np.tanh(np.stack([R[:, 0, 0] * dv[0] + R[:, 2, 0] * dv[1], R[:, 0, 2] * dv[0] + R[:, 2, 2] * dv[1]], 1) / 0.5)
        self.field = self.halo(HALO) if FIELD else np.zeros((n, 2))      # the touch-through layer: felt as pressure, 0 at its edge, 1 at the surface
        self.selfp = selfp; self.vic = np.tanh(self.V @ np.maximum(np.tanh(pres / 2), self.field)); self.nself = len(selfs); self.tsegs = sorted({k for k, _ in patches}); self.nseg = len(self.tsegs)
        return pres, len(patches)

    def halo(self, reach):
        """for every segment, how deep its skin is in the object's halo: 0 at reach metres from the surface or further, 1 at touch"""
        ft = np.zeros(6); out = np.zeros((self.n, 2)); d = self.d
        for gi, k in self.gidx.items():
            best = reach; near = None
            for o in self.ogs:
                dm = mujoco.mj_geomDistance(self.m, d, gi, o, reach, ft)
                if dm < best: best = dm; near = ft[3:6].copy()            # the nearest point on the object
            if near is not None:
                b = self.bid[k]; loc = d.xmat[b].reshape(3, 3).T @ ((near if best > 0 else d.xpos[self.ob]) - d.xpos[b]); out[k, 0 if loc[0] > 0 else 1] = min(1.0, 1 - best / reach)
        return out

    def near(self, reach=0.10):
        """(segments whose skin is within reach of the object's surface, how many of those touch it)"""
        ft = np.zeros(6); g = [gi for gi in self.gidx if min(mujoco.mj_geomDistance(self.m, self.d, gi, o, reach, ft) for o in self.ogs) < reach]
        tch = set()
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            for me, other in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if other in self.ogs and me in self.gidx: tch.add(me)
        return len(g), len(tch)

    def points(self):
        d = self.d; p = [d.xpos[b][[0, 2]] for b in self.bid]; R = d.xmat[self.bid[-1]].reshape(3, 3); tip = d.xpos[self.bid[-1]] + R @ np.array([0, 0, -tt.LENGTH / self.n]); return np.array(p + [tip[[0, 2]]])

    def bead_xy(self): return [self.d.xpos[b][[0, 2]].copy() for b in self.beads]

    def obj_pose(self):
        d = self.d; R = d.xmat[self.ob].reshape(3, 3); return d.xpos[self.ob][[0, 2]].copy(), float(np.arctan2(-R[2, 0], R[0, 0]))


class Cell:
    """one shared cell, used twice per segment: once as seen from the right side, once mirrored (angle and speed negated, the two
    sides and the paired message channels swapped). So left and right are the same numbers and a straight, untouched arm cannot lean."""
    def __init__(self, th, n):
        i = 0; self.W1 = th[i:i + NIN * HID].reshape(HID, NIN); i += NIN * HID; self.b1 = th[i:i + HID]; i += HID; self.W2 = th[i:i + HID * NOUT].reshape(NOUT, HID); i += HID * NOUT; self.b2 = th[i:]
        self.n = n; self.up = np.zeros((n, 2)); self.down = np.zeros((n, 2)); self.own = np.zeros((n, 2))

    def __call__(self, W, pres, t):
        n = self.n; q, v = W.d.qpos[:n], W.d.qvel[:n]; z = np.zeros((1, 2)); p = np.maximum(np.tanh(pres / 2), W.field)
        vic, sf = W.vic, np.tanh(W.selfp / 2)
        if MIRROR == 'touch': p = p[:, ::-1]; vic = vic[:, ::-1]          # operation: the touch is reported on the other side (the response to a touch is mirrored, the rest of the cell is untouched)
        _ = 0; ab = np.concatenate([z, self.down[:-1]]); be = np.concatenate([self.up[1:], z]); one = np.ones((n, 1))
        # side 0 of a segment is its local +x; a positive joint angle bends the part below towards -x, so muscle L (gear -1) curls towards side 0
        xa = np.concatenate([(-q / tt.JMAX)[:, None], -np.tanh(v / 5)[:, None], p, ab, be, self.own, one] + ([vic, sf] if NEW else []) + ([W.aim] if AIM else []), 1)                       # as seen from side 0
        xb = np.concatenate([(q / tt.JMAX)[:, None], np.tanh(v / 5)[:, None], p[:, ::-1], ab[:, ::-1], be[:, ::-1], self.own[:, ::-1], one] + ([vic[:, ::-1], sf[:, ::-1]] if NEW else []) + ([W.aim * np.array([-1.0, 1.0])] if AIM else []), 1)   # mirrored
        oa = np.tanh(xa @ self.W1.T + self.b1) @ self.W2.T + self.b2; ob = np.tanh(xb @ self.W1.T + self.b1) @ self.W2.T + self.b2
        self.up = np.tanh(np.stack([oa[:, 1], ob[:, 1]], 1)); self.down = np.tanh(np.stack([oa[:, 2], ob[:, 2]], 1)); self.own = np.tanh(np.stack([oa[:, 3], ob[:, 3]], 1))
        sg = lambda u: 1 / (1 + np.exp(-(u - 2.0)))                                                                                   # muscles start nearly relaxed
        aR, aL = sg(ob[:, 0]), sg(oa[:, 0])
        if MIRROR == 'muscle': aR, aL = aL, aR      # operation: the two muscles swapped
        return aR, aL, (np.ones(n) if SUCKON else np.maximum(0.0, np.tanh(0.5 * (oa[:, 4] + ob[:, 4]))) if (SUCK and not NOSUCK) else None)      # the sucker is off until its numbers say otherwise                                         # aR, aL (aL = the pass seen from side 0), sucker


LATCH, IK_FROM, IK_UP, SQ = E('LATCH', '1') == '1', int(E('IK_FROM', '1')), E('IK_UP', 'cell'), float(E('SQ', '1.0'))      # teacher variants
REFF = (1.0, 1.2, 0.75)      # the object as a circle for the teacher: round, square, long (x its size)
WRAPMAX = 4.4               # the arm is laid at most this far round the object (rad), so it does not meet itself


def shown(W):
    """The teacher (it sees the object; the cell does not). Inverse kinematics for touch: from the topmost touching segment on, the joint
    angles that lay the arm round the object - each segment a tangent of a circle of the object's size plus the arm's own radius - at most
    WRAPMAX round, the rest straight. Solved again every tick from wherever arm and object are. Returns (wanted angles, which joints it
    speaks for) or None before the first touch. Joints above the touch are left to the cell (the push)."""
    n = W.n
    if W.tsegs: W.k0 = W.tsegs[0] if (W.k0 is None or not LATCH) else min(W.k0, W.tsegs[0])      # LATCH: the touch point only ever moves towards the base
    if W.k0 is None: return None
    k0 = W.k0; b = W.bid[k0]; d = W.d; loc = d.xmat[b].reshape(3, 3).T @ (d.xpos[W.ob] - d.xpos[b]); sgn = -1.0 if loc[0] > 0 else 1.0      # object on side 0 (+x): curl with negative angles
    sl = tt.LENGTH / n; r = tt.radii(n); R = SQ * (1.1 if W.p.get('blob') else REFF[W.p['shape']]) * W.p['size'];      # SQ < 1: aim inside the surface, so the arm presses
    q = np.zeros(n); mask = np.zeros(n, bool); tot = 0.0
    for j in range(k0 + IK_FROM, n):
        th = min(tt.JMAX, 2 * np.arctan((sl / 2) / (R + r[j]))); mask[j] = True
        if tot + th <= WRAPMAX: q[j] = sgn * th; tot += th
    return q, mask


class Shown:
    """the shown movement, played: the pushing cell drives the arm; below the touch the joints are driven to the teacher's angles"""
    def __init__(self, th, n): self.cell = Cell(th, n); self.n = n
    def __call__(self, W, pres, t):
        aR, aL, sk = self.cell(W, pres, t); T = shown(W)
        if IK_UP == 'limp': aR = np.zeros(self.n); aL = np.zeros(self.n)
        if IK_UP == 'stiff': aR = np.full(self.n, 0.3); aL = np.full(self.n, 0.3)
        if T is not None:
            q, mask = T; f = np.clip(q / tt.MUSCTH, -1, 1); aR = np.where(mask, 0.5 * (1 + f), aR); aL = np.where(mask, 0.5 * (1 - f), aL)     # a co-contracted pair rests at angle MUSCTH (aR - aL) / (aR + aL)
        return aR, aL, sk


class Fixed:   # references: limp, stiff, and a hand-written curl towards the touch (not a teacher: nothing copies it)
    def __init__(self, kind, n): self.kind, self.n, self.k, self.s = kind, n, None, 0
    def __call__(self, W, pres, t):
        n = self.n; aR = np.zeros(n); aL = np.zeros(n)
        if self.kind == 'stiff': aR += 0.3; aL += 0.3
        if self.kind.startswith('reflex'):
            if self.k is None and pres.sum() > 0: k, s = np.unravel_index(np.argmax(pres), pres.shape); self.k, self.s = int(k), int(s)
            if self.k is not None:
                flip = self.kind == 'reflex-'; (aL if (self.s == 0) != flip else aR)[self.k:] = 0.6
        return aR, aL, (np.ones(n) if SUCKON else None)


def episode(n, p, ctl, trace=False, lam=0.0):
    W = World(n, p); nt = int(T_END / DTT); c = np.zeros(nt); pres = np.zeros((n, 2)); tr = []
    x1 = None; sg = np.zeros(nt); sl = np.zeros(nt); nr = [0, 0]; pm = [0.0, 0]; hl = np.zeros(nt); sk_all = 0.0; sk_t = [0.0, 0]; sk_n = [0.0, 0]; tg = [0, 0]; dT = np.full(nt, np.nan); D0 = None
    for t in range(nt):
        aR, aL, sk = ctl(W, pres, t); pres, k = W.step(aR, aL, sk); c[t] = k; sg[t] = W.nseg; sl[t] = W.nself
        if SUCK or SUCKON:
            sk_all += float(W.suck.mean()); on_ = np.zeros(n, bool); on_[W.tsegs] = True
            if on_.any(): sk_t[0] += float(W.suck[on_].mean()); sk_t[1] += 1
            if (~on_).any(): sk_n[0] += float(W.suck[~on_].mean()); sk_n[1] += 1
        if W.tug_on: tg[0] += int(k > 0); tg[1] += 1
        if STEP == 7:
            dT[t] = float(np.linalg.norm(W.d.xpos[W.ob][[0, 2]] - W.tgt))
            if D0 is None and W.touched: D0 = max(0.05, dT[t])
        if DIAG and t % 5 == 0 and t >= W.t_arr: a_, b_ = W.near(); nr[0] += a_; nr[1] += b_
        if STEP >= 5 and t >= W.t_arr: hl[t] = W.field.sum() if FIELD else W.nseg      # with no layer left, a segment counts when it really touches
        if lam > 0 or DIAG:
            T = shown(W)
            if T is not None and T[1].any(): pm[0] += float(np.minimum(1, np.abs(W.d.qpos[:n] - T[0])[T[1]] / tt.JMAX).mean()); pm[1] += 1
        if x1 is None and W.touched: x1 = float(W.d.xpos[W.ob][0])
        if trace and t % 5 == 0: tr.append((W.points(), *W.obj_pose(), k, W.bead_xy()))
    a = min(W.t_arr, nt - 1); seg = c[a:]; on = seg > 0; best = run = 0
    cc = np.minimum(1, seg / ENOUGH)
    for o, w in zip(on, cc): run = run + w if o else 0; best = max(best, run)     # an unbroken touch counts by how much skin is in it
    en = seg >= ENOUGH; b2 = r2 = 0
    for o in en: r2 = r2 + 1 if o else 0; b2 = max(b2, r2)
    s1 = 0.5 * float(cc.mean()) + 0.5 * best / len(seg); s2 = 0.5 * float(en.mean()) + 0.5 * b2 / len(seg)      # step 1: any touch, graded; step 2: only enough skin counts
    s3 = float((sg[a:] - sl[a:]).mean()) / 2      # lesson 3: every segment's own touch time on the object, minus its time touching its own arm (2 segments touching = 1)
    s5 = float((hl[a:] - SELFW * sl[a:]).mean()) / 2      # lesson 5 (owner, 22:47): every segment's depth in the object's halo (1 at touch), minus its time touching its own arm (2 segments at touch = 1)
    match = 1 - pm[0] / pm[1] if pm[1] else 0.0      # how close the joints below the touch are to the shown angles (1 = the same)
    pr = s1 if STEP == 1 else 0.5 * s1 + 0.5 * (s2 if STEP == 2 else s5 if STEP >= 5 else s3)
    if STEP == 6: pr -= SUCKCOST * sk_all / nt
    aim = {}
    if STEP == 7:      # school 2 (owner): "move as close as possible to the target and let go"
        if D0 is None: pr = 0.0; aim = dict(d0=float(dT[a]), d_end=float(dT[-1]), d_best=float(np.nanmin(dT)), released=0.0, close_end=0.0)
        else:
            t1 = int(np.argmax(~np.isnan(dT) & (np.arange(nt) >= (W.t_touch or 0)))); cl = 1 - np.minimum(1, dT[t1:] / D0); rel = float(1 - on[-25:].mean())
            pr = 0.25 * float(cl.mean()) + 0.25 * float(cl.max()) + 0.25 * float(cl[-1]) + 0.25 * float(cl[-1]) * rel - 0.1 * float((sl[a:] > 0).mean()) - SUCKCOST * sk_all / nt
            aim = dict(d0=D0, d_end=float(dT[-1]), d_best=float(np.nanmin(dT[t1:])), released=rel, close_end=float(cl[-1]))
    out = dict(score=pr + lam * match, principles=pr, match=match, halo=s5, **aim, suck_touching=(sk_t[0] / sk_t[1] if sk_t[1] else 0.0), suck_free=(sk_n[0] / sk_n[1] if sk_n[1] else 0.0),
               tug_touch=(tg[0] / tg[1] if tg[1] else 0.0), tugged=float(tg[1] > 0), tug_dist=(float(np.linalg.norm(W.d.xpos[W.ob] - W.x_tug)) if W.x_tug is not None else 0.0), step1=s1, step2=s2, step3=s3, segs=float(sg[a:].mean()), selftouch=float((sl[a:] > 0).mean()), near_share=(nr[1] / nr[0] if nr[0] else 0.0), near_n=nr[0] / max(1, len(range(a, nt, 5))), touch=float(on.mean()), enough=float((seg >= ENOUGH).mean()), longest=float(max((len(r) for r in ''.join('1' if o else '0' for o in on).split('0')), default=0)) * DTT, end=float(on[-25:].mean()),
               moved=0.0 if x1 is None else p['side'] * (float(W.d.xpos[W.ob][0]) - x1))     # + = pushed back the way it came, - = pulled through to the arm's other side
    return (out, tr) if trace else out


def set_halo(h):
    """the depth of the touch-through layer (m); 0 = no layer, only real touch is felt and counted"""
    global HALO, FIELD
    HALO = float(h); FIELD = STEP >= 5 and HALO > 0


def make(who, n):
    if isinstance(who, tuple): return Shown(who[1], n)
    if isinstance(who, np.ndarray): return Cell(who, n)
    return Fixed(who, n)


def _job(a):
    n, p, who = a[:3]
    if len(a) > 3: set_halo(a[3])
    return episode(n, p, make(who, n))


def evaluate(pool, who, n, objs, halo=None):
    rs = pool.map(_job, [(n, p, who) + (() if halo is None else (halo,)) for p in objs]); return {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}


def _fit(a):
    th, n, objs, lam = a[:4]
    if len(a) > 4: set_halo(a[4])
    return float(np.mean([episode(n, p, Cell(th, n), lam=lam)['score'] for p in objs]))


def train(seed):
    from multiprocessing import get_context
    rng = np.random.default_rng(seed); th = 0.1 * rng.standard_normal(DIM); sig, lr = 0.08, 0.03; m1 = np.zeros(DIM); m2 = np.zeros(DIM)
    val = sample_objects(24, 77_000); best = (-1, th.copy()); log = []; t0 = time.time(); g0 = 0
    if E('FROM'):
        th = widen(np.load(f"{HERE}/runs/tcontact_{E('FROM')}_{seed}.npz")[E('FROMKEY', 'theta')])
        if E('ZEROSUCK') == '1': W2 = th[NIN * HID + HID:NIN * HID + HID + HID * NOUT].reshape(NOUT, HID); W2[4] = 0.0; th[-1] = 0.0      # the sucker output starts silent
        best = (-1, th.copy())      # start from another lesson's cell (additive steps)
    if E('MORE') == '1':     # carry on from the last weights of an earlier run of this seed (same check objects, so the best is comparable)
        z = np.load(f'{HERE}/runs/tcontact_{TAG}_{seed}.npz'); J = json.load(open(f'{HERE}/results/contact/train_{TAG}_{seed}.json')); th = z['last'].copy(); best = (J['best_val'], z['theta'].copy()); log = J['log']; g0 = J['gens']
        rng = np.random.default_rng(seed + 1000 * g0)
    halos = [float(x) for x in E('HALOS').split(',')] if E('HALOS') else None; stage = int(E('STAGE', '30')); snaps = {}      # HALOS=0.07,0.05,...,0: the layer is thinned in stages of STAGE generations
    with get_context('fork').Pool(int(E('PROCS', '2'))) as pool:
        for g in range(GENS + 1):
            h = None if halos is None else halos[min(len(halos) - 1, g // stage)]
            if halos is not None and g % stage == 0 and g // stage < len(halos): best = (-1, th.copy()); snaps[f'start_{h}'] = th.copy()      # a new thickness: scores are not comparable with the last one
            if g % 10 == 0:
                v = evaluate(pool, th, N_TRAIN, val, h); v['halo_m'] = HALO if h is None else h; log.append(dict(gen=g0 + g, **v, secs=round(time.time() - t0)))
                if v['score'] > best[0]: best = (v['score'], th.copy())      # keep the best on the fixed check objects (rigid, this lesson's score, no showing)
                print(f"seed {seed} gen {g0 + g}: score {v['score']:.3f} segs {v.get('segs', 0):.2f} self {v.get('selftouch', 0):.2f} touch {v['touch']:.2f} enough {v['enough']:.2f} longest {v['longest']:.2f} s  ({time.time() - t0:.0f} s)", flush=True)
            if g == GENS: break
            objs = sample_objects(OBJ, 1_000_000 * seed + g0 + g); eps = rng.standard_normal((PAIRS, DIM))
            lam = 0.0 if not (STEP == 4 or E('HINT') == '1') else LAM0 * min(1.0, max(0.0, (FADE1 - (g0 + g)) / max(1, FADE1 - FADE0)))      # lesson 4 only (or HINT=1): the showing counts fully until FADE0, fades to nothing by FADE1. NOTE 2026-12-07: until this fix the hint was also on, by mistake, in every STEP=5 run (tags hard_s5, hard_s5w, hard_s5t)
            f = np.array(pool.map(_fit, [(th + s * sig * e, N_TRAIN, objs, lam) + (() if h is None else (h,)) for e in eps for s in (1, -1)])).reshape(PAIRS, 2)
            r = np.argsort(np.argsort(f.ravel())).reshape(PAIRS, 2) / (2 * PAIRS - 1) - 0.5; grad = ((r[:, 0] - r[:, 1])[:, None] * eps).sum(0) / (PAIRS * sig)
            m1 = 0.9 * m1 + 0.1 * grad; m2 = 0.999 * m2 + 0.001 * grad ** 2; th = th + lr * (m1 / (1 - 0.9 ** (g + 1))) / (np.sqrt(m2 / (1 - 0.999 ** (g + 1))) + 1e-8)
    os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results/contact', exist_ok=True)
    np.savez(f'{HERE}/runs/tcontact_{TAG}_{seed}.npz', theta=best[1], last=th, **{k.replace('.', 'p'): v for k, v in snaps.items()}); json.dump(dict(seed=seed, tag=TAG, n_train=N_TRAIN, gens=g0 + GENS, pairs=PAIRS, obj=OBJ, best_val=best[0], log=log), open(f'{HERE}/results/contact/train_{TAG}_{seed}.json', 'w'), indent=1)


def widen(th):
    """a cell of an earlier lesson (11 inputs) as a cell of lesson 3 (15): the same numbers, the new inputs start with zero weight"""
    if len(th) == DIM: return th.copy()
    k = (len(th) - HID - HID * NOUT - NOUT) // HID      # how many inputs the older cell has (11, 15 or 17)
    W1 = th[:k * HID].reshape(HID, k); return np.concatenate([np.concatenate([W1, np.zeros((HID, NIN - k))], 1).ravel(), th[k * HID:]])


def load(who):
    if who in ('limp', 'stiff', 'reflex', 'reflex-'): return who
    if who == 'random': return 0.1 * np.random.default_rng(999).standard_normal(DIM)
    if who.startswith('shown'): return ('shown', widen(np.load(f"{HERE}/runs/tcontact_hard_{who[5:]}.npz")['theta']))      # shown<seed>: the teacher played on that seed's pushing cell
    return widen(np.load(f"{HERE}/runs/tcontact_{E('USE', TAG)}_{who}.npz")[E('USEKEY', 'theta')])      # USE=<tag>: test another lesson's cell in this lesson's world


if __name__ == '__main__':
    if sys.argv[1] == 'train': train(int(sys.argv[2]))
    else:
        from multiprocessing import get_context
        who = sys.argv[2]; ns = [int(sys.argv[3])] if len(sys.argv) > 3 else [8, 16]; objs = sample_objects(100, 31_000)
        if E('BLOB') == '1': objs = [dict(p, blob=True) for p in objs]
        _ = 0; os.makedirs(f'{HERE}/results/contact', exist_ok=True)
        with get_context('fork').Pool(int(E('PROCS', '2'))) as pool:
            for n in ns:
                r = evaluate(pool, load(who), n, objs); out = dict(who=who, tag=TAG, n=n, halo_m=HALO if FIELD else 0.0, selfw=SELFW, grip=GRIP, suck=SUCK, mirror=MIRROR, suckon=SUCKON, blob=E('BLOB') == '1', sq=SQ, ik_from=IK_FROM, ik_up=IK_UP, **r); print(json.dumps(out), flush=True)
                open(f"{HERE}/results/contact/eval_{TAG}{'_ops' if MIRROR or SUCKON else ''}.jsonl", 'a').write(json.dumps(out) + '\n')
