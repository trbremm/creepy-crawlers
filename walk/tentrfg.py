"""Reach, feel, grab as one (owner 2026-12-06: picked "reach, feel, grab as one"; "I want the glue layer to also be trained (if we
can stay away from the manual rules towards the end. Scaffolding is fine)"; "Use all of our learned lessons, eigen dials, scaling,
layering etc").
World: the redesigned-muscle arm (16 segments by default) hangs still. An object (round / square / long, 3-15 cm) rests on a post
somewhere in reach (0.5-1.3 m from the base). The arm must find it (it sees where it is: the eye at the base, as the reach cell),
feel it (the touch school reads the skin of the arm in whatever pose it is in), and hold it: at T_DROP the post is taken away; held
= the arm touches the object in the last 0.2 s and it is less than 10 cm below where it rested.
Frozen skills (trained small, earlier):
  reach  tskill_reach_<s>_musc_eye_radial_scratch_m24 (8 segments; nerve: tip minus target)
  feel   ttouch2_n16_shared_<s> (the touch school, 16 segments, still arm)
  bend   tcomb_bend_<s>_8to16 (copies the scale-free curl rule; trained on 8, 12, 16 segments)
Skin on a bent arm: the touch school's 16 pressure points per segment, placed along each segment and 1 cm out on both sides of it
in the segment's own frame; each reads how far the object squeezes the skin there (as tenttouch.py, but for any pose).
This file, step 1: the world, the skills, and the hand-written switch (the scaffold): reach until something touches, keep pressing
for TP s while the touch school reads, then latch its guess and hand over to the bend cell.
  python tentrfg.py switch       the switch with the touch school's guess / with the true contact / reach only -> results/feel/rfg_switch.json
"""
import os, sys, json, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentfeel as F   # first: it sets the arm's env defaults (MUSCTH 2.4, MUSCG 3, PRESS 2...) before tentacle reads them
import tentacle as tt
import tenttouch as tc
import tentcomb as C
import torch
E = os.environ.get
DTT, TICK = 0.02, 10
T_DROP, T_END, TP = float(E('T_DROP', '5.0')), float(E('T_END', '7.0')), float(E('TP', '1.0'))
OUT = F.OUT
VERT, BESIDE = int(E('VERT', '0')), float(E('BESIDE', '0'))
OBJR, OBJA = [float(v) for v in E('OBJR', '0.5,1.3').split(',')], float(E('OBJA', '1.2'))   # where objects sit: distance from the base, angle from straight down


def obj_bottom(shape, size, rot):
    """(dx, dz down) of the object's lowest point relative to its centre"""
    g = np.linspace(-0.25, 0.25, 501); X, Z = np.meshgrid(g, g, indexing='ij'); inside = tc.sdf(shape, size, rot, 0.0, 0.0, X, Z) <= 0
    j = np.argmax(np.where(inside, Z, -1).max(0) if False else np.where(inside, Z, -9)); i = np.unravel_index(j, X.shape); return float(X[i]), float(Z[i])


def sample_objects(count, seed):
    rng = np.random.default_rng(seed); out = []
    while len(out) < count:
        sh = int(rng.integers(3)); size = float(rng.uniform(0.03, 0.15)); rot = float(rng.uniform(0, np.pi / 2 if sh == 1 else np.pi))
        r = rng.uniform(*OBJR); a = rng.uniform(-OBJA, OBJA); x, z = r * np.sin(a), tt.BASEZ - r * np.cos(a)
        bx, bz = obj_bottom(sh, size, rot)
        if abs(x) < size * 1.5 + 0.1 or z - bz < 0.3 or z + size * 1.5 > tt.BASEZ - 0.1: continue
        out.append(dict(shape=sh, size=size, rot=rot, x=float(x), z=float(z), bx=bx, bz=bz))
    return out


class World:
    def __init__(self, p, n):
        self.p, self.n = p, n; C.set_n(n); top = p['z'] - p['bz']; px = p['x'] + p['bx']
        post = f'<geom name="post" type="box" pos="{px:.4f} 0 {top / 2:.4f}" size="0.03 0.05 {top / 2 - 0.0005:.4f}" contype="0" conaffinity="0" rgba="0.5 0.5 0.5 1"/>'
        xs = tt.xml(n, muscles=True, floor=True).replace('<worldbody>', '<worldbody>' + post).replace('</worldbody>', f'<body name="obj" pos="{p["x"]:.5f} 0 {p["z"]:.5f}"><freejoint name="oj"/>{F.obj_geom(p["shape"], p["size"], p["rot"])}</body></worldbody>')
        T = tt.Tentacle.__new__(tt.Tentacle); T.n, T.na, T.sl = n, 2 * n, tt.LENGTH / n; T.m = mujoco.MjModel.from_xml_string(xs); T.d = mujoco.MjData(T.m)
        T.gid = np.array([mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, f'g{k}') for k in range(n)]); T.bid = np.array([mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_BODY, f's{k}') for k in range(n)])
        self.T = T; T.reset(); self.ob = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_BODY, 'obj'); self.og = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'obj')
        self.post = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'post'); self.gidx = {g: k for k, g in enumerate(T.gid)}
        jn = T.m.body_jntadr[self.ob]; self.qa, self.va = T.m.jnt_qposadr[jn], T.m.jnt_dofadr[jn]; self.q0 = T.d.qpos[self.qa:self.qa + 7].copy(); self.dropped = False
        mujoco.mj_forward(T.m, T.d); self.z0 = float(T.d.xpos[self.ob][2]); self.rng = np.random.default_rng(int(p['x'] * 1e6) % 2 ** 31)
        a = (np.arange(tc.K) + 0.5) / tc.K; self.ka = a; r = tt.radii(n); self.rr = np.stack([r[k] + (r[min(k + 1, n - 1)] - r[k]) * a for k in range(n)]) + tc.HS

    def drop_post(self): self.T.m.geom_pos[self.post] = [50.0, 0.0, -5.0]; self.dropped = True

    def hold(self):
        """until T_DROP the post holds the object fixed in place (it cannot be knocked off; a narrow post under a free object let it
        roll off before the arm arrived)"""
        if not self.dropped: T = self.T; T.d.qpos[self.qa:self.qa + 7] = self.q0; T.d.qvel[self.va:self.va + 6] = 0.0; mujoco.mj_forward(T.m, T.d)

    def obj_xz(self): return self.T.d.xpos[self.ob][[0, 2]].copy()

    def obj_rot(self):
        R = self.T.d.xmat[self.ob].reshape(3, 3); return float(np.arctan2(-R[2, 0], R[0, 0]))   # rotation about y, as obj_geom's euler

    def senses(self):
        T, n = self.T, self.n; q, v = T.d.qpos[:n], T.d.qvel[:n]; a = np.cumsum(q); P = T.points()
        touch = np.zeros(n) if T.d.ncon == 0 else np.tanh(T.touch() / 5)
        return np.stack([q / tt.JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), touch, np.zeros(n)], 1), P

    def skin(self, P):
        """(n, 16) log1p(mm squeezed) at the pressure points, in each segment's own frame (side 0 = +x when hanging straight)"""
        d = P[1:] - P[:-1]; u = d / np.linalg.norm(d, axis=1, keepdims=True); w = np.stack([-u[:, 1], u[:, 0]], 1)
        base = P[:-1, None, :] + self.ka[None, :, None] * d[:, None, :]
        pts = np.stack([base + self.rr[..., None] * w[:, None, :], base - self.rr[..., None] * w[:, None, :]], 1)   # (n, 2, K, 2)
        c = self.obj_xz(); p = self.p; rot = self.obj_rot() + p['rot'] if p['shape'] else 0.0
        sd = tc.sdf(p['shape'], p['size'], rot, c[0], tt.BASEZ - c[1], pts[..., 0], tt.BASEZ - pts[..., 1])
        pen = np.maximum(0, -sd); pen = np.maximum(0, pen + tc.NOISE * self.rng.standard_normal(pen.shape) * (pen > 0))
        return np.log1p(1000 * pen).reshape(self.n, 2 * tc.K)

    def contacts(self):
        T = self.T; ks = {}
        c6 = np.zeros(6)
        for i, c in enumerate(T.d.contact[:T.d.ncon]):
            for me, other in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if other == self.og and me in self.gidx: ks[self.gidx[me]] = c.pos[[0, 2]].copy()
        return ks


class FeelSchool:
    """the touch school run tick by tick on the live skin (its GRU state carried over)"""
    def __init__(self, gseed, n):
        self.net = tc.Brain(); self.net.load_state_dict(torch.load(f'{HERE}/runs/ttouch2_n16_shared_{gseed}.pt')); self.net.eval(); self.h = torch.zeros(1, n, tc.HID); self.n = n

    @torch.no_grad()
    def step(self, skin):
        net, h = self.net, self.h; z = h.new_zeros(1, 1, tc.HID); nb = torch.cat([torch.cat([z, h[:, :-1]], 1), torch.cat([h[:, 1:], z], 1)], 2); m = net.msg(nb)
        x = torch.cat([torch.tensor(skin, dtype=torch.float32)[None], m], 2); self.h = net.cells[0](x.reshape(self.n, -1), h.reshape(self.n, -1)).reshape(1, self.n, tc.HID)
        w = net.where(self.h); att = torch.softmax(w[0, :, 0], 0); k = int(att.argmax()); what = net.what((att[None, :, None] * self.h).sum(1))[0]
        return dict(seg=k, side=1 if float(w[0, k, 2]) > 0 else -1, along=float(torch.sigmoid(w[0, k, 1])), conf=float(att.max()), size=float(torch.exp(what[3])),
                    pshape=torch.softmax(what[:3], 0).numpy(), att=att.numpy())


def reach_theta(seed): return F.pad(np.load(f'{HERE}/runs/tskill_reach_{seed}_musc_eye_radial_scratch_m24.npz')['theta'])


def bend_net(seed):
    net = C.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tcomb_bend_{seed}_8to16.pt')); net.eval(); return net


def true_contact(W, ks, P):
    """the true touch: the contacted segment nearest the base, and the side of the object in that segment's frame"""
    k = min(ks); d = P[k + 1] - P[k]; u = d / np.linalg.norm(d); w = np.array([-u[1], u[0]]); side = 1 if (W.obj_xz() - P[k]) @ w > 0 else -1
    return dict(seg=k, side=side, along=0.5, size=0.09, pshape=np.full(3, 1 / 3))


class ExactReach:
    """the exact reach rule (scaffold): the joint targets step from the current pose along the Jacobian transpose of a point on the
    arm, LEAD m above the tip, towards the object's centre; held with gravity compensation (tentfeel.acts_for). Pressing that point
    into the object leaves LEAD m of arm below the contact to curl around it (reaching with the tip itself leaves nothing to curl)."""
    def __init__(self, W, lead=float(E('LEAD', '0.45')), gain=float(E('RGAIN', '0.5'))):
        p = W.p; c = W.obj_xz(); self.tgt = c - np.array([np.sign(c[0]) * BESIDE * p['size'], float(E('UNDER', '0.0')) * (abs(p['bz']) + 0.04)])   # BESIDE: stop short of the centre, on the near side; UNDER=1: aim just under the object
        self.gain, self.lead = gain, lead
        n = W.n; self.k = max(0, n - 1 - int(round(lead / (tt.LENGTH / n))))
        self.jp = np.zeros((3, W.T.m.nv)); self.jr = np.zeros((3, W.T.m.nv)); self.q = None

    def __call__(self, W, own, P, t):
        T, n = W.T, W.n; pt = P[self.k + 1]; mujoco.mj_jac(T.m, T.d, self.jp, self.jr, np.array([pt[0], 0.0, pt[1]]), T.bid[self.k]); J = self.jp[[0, 2]][:, :n]
        self.q = np.clip(T.d.qpos[:n] + self.gain * (J.T @ (self.tgt - pt)) / tt.LENGTH, -tt.JMAX, tt.JMAX); self.q[self.k + 1:] = 0.0   # the part below hangs relaxed
        if VERT: self.q[self.k + 1] = np.clip(-np.sum(self.q[:self.k + 1]), -tt.JMAX, tt.JMAX)   # VERT: the part below hangs straight down
        return F.acts_for(self.q, W)


def half_width(shape, size, rot):
    g = np.linspace(-0.3, 0.3, 601); X, Z = np.meshgrid(g, g, indexing='ij'); return float(np.abs(X[tc.sdf(shape, size, rot, 0.0, 0.0, X, Z) <= 0]).max())


class HangReach(ExactReach):
    """the 'hang beside' reach (scaffold): the bend skill was trained on a straight hanging arm with the object pressed against its
    side, so recreate that: the point LEAD m above the tip goes to UP m above the object's centre, on the base side, and everything
    below it hangs straight down; then the arm closes in sideways (CLOSE m/s) until it touches."""
    def __init__(self, W, lead=float(E('LEAD', '0.45')), gain=float(E('RGAIN', '0.5'))):
        super().__init__(W, lead, gain); p = W.p; self.c = W.obj_xz(); self.s = np.sign(self.c[0]); self.hw = half_width(p['shape'], p['size'], p['rot'])
        self.r = float(tt.radii(W.n)[self.k + 1]) if self.k + 1 < W.n else 0.03
        self.t0 = None; self.ready = False; self.tgt = self.c + np.array([-self.s * (self.hw + self.r + float(E('CLEAR', '0.12'))), float(E('UP', '0.1'))])

    def __call__(self, W, own, P, t):
        T, n = W.T, W.n; pt = P[self.k + 1]; far = self.hw + self.r + float(E('CLEAR', '0.12'))
        if self.t0 is None and ((np.linalg.norm(pt - self.tgt) < 0.03 and np.abs(T.d.qvel[:n]).max() < 0.5) or t * DTT > float(E('SETTLE', '2.5'))): self.t0 = t; self.ready = True   # in place, now close in
        d = far if self.t0 is None else max(0.0, far - float(E('CLOSE', '0.04')) * (t - self.t0) * DTT)
        self.tgt = self.c + np.array([-self.s * d, float(E('UP', '0.1'))])
        mujoco.mj_jac(T.m, T.d, self.jp, self.jr, np.array([pt[0], 0.0, pt[1]]), T.bid[self.k]); J = self.jp[[0, 2]][:, :n]
        self.q = np.clip(T.d.qpos[:n] + self.gain * (J.T @ (self.tgt - pt)) / tt.LENGTH, -tt.JMAX, tt.JMAX); self.q[self.k + 1:] = 0.0
        self.q[self.k + 1] = np.clip(-np.sum(self.q[:self.k + 1]), -tt.JMAX, tt.JMAX)
        return F.acts_for(self.q, W)


def fk(q, n=None):
    """planar forward kinematics of the first len(q) segments of an n-segment arm (checked against MuJoCo to 1e-15): joint points (x, z)"""
    a = np.cumsum(q); SLn = tt.LENGTH / (n or len(q)); return np.concatenate([[[0.0, tt.BASEZ]], np.array([0.0, tt.BASEZ]) + np.cumsum(SLn * np.stack([-np.sin(a), -np.cos(a)], 1), 0)])


def ik(k, tgt, n, q0=None, lam=0.02, qmax=1.0, iters=300):
    """joints 0..k that put joint point k + 1 at tgt with the segment below it hanging straight down (its absolute angle undone by
    joint k + 1, so |sum q[:k+1]| <= qmax), smallest bends otherwise (damped least squares). Returns q (n,) and the miss (m)."""
    q = np.zeros(n) if q0 is None else q0.copy(); q[k + 1:] = 0.0; SLn = tt.LENGTH / n
    for _ in range(iters):
        a = np.cumsum(q[:k + 1]); P = fk(q[:k + 1], n)[-1]; e = tgt - P
        d = SLn * np.stack([-np.cos(a), np.sin(a)], 1); J = np.cumsum(d[::-1], 0)[::-1].T   # dP/dq_j = sum_{i>=j} d_i
        over = a[-1] - np.clip(a[-1], -qmax, qmax); Jc = np.ones((1, k + 1))   # the last absolute angle must stay undoable
        A = np.concatenate([J, 3 * Jc]); r = np.concatenate([e, [-3 * over]])
        dq = np.linalg.solve(A.T @ A + lam * np.eye(k + 1), A.T @ r - lam * q[:k + 1] * 0.1); q[:k + 1] = np.clip(q[:k + 1] + dq, -qmax, qmax)
    q[k + 1] = np.clip(-np.sum(q[:k + 1]), -tt.JMAX, tt.JMAX); return q, float(np.linalg.norm(tgt - fk(q[:k + 1], n)[-1]))


class PoseReach:
    """scaffold reach by planned poses (no online integration): solve the 'hang beside' pose at a clearance (CLEAR m from the object's
    side) and the touching pose (PRESS_IN m into it), then glide joint targets: rest -> beside over T_APP s, beside -> touching over
    T_IN s; held with gravity compensation. ready (touches count) only once beside."""
    def __init__(self, W, lead=float(E('PLEAD', '0.6')), up=float(E('UP', '0.15')), clear=float(E('CLEAR', '0.1')), press=float(E('PRESS_IN', '0.05'))):
        p, n = W.p, W.n; c = W.obj_xz(); s = np.sign(c[0]); hw = half_width(p['shape'], p['size'], p['rot']); self.k = k = max(0, n - 1 - int(round(lead / (tt.LENGTH / n))))
        r = float(tt.radii(n)[min(k + 1, n - 1)]); self.qa, self.miss_a = ik(k, c + np.array([-s * (hw + r + clear), up]), n)
        self.qb, self.miss_b = ik(k, c + np.array([-s * (hw + r - press), up]), n, self.qa)
        self.ta, self.tb = float(E('T_APP', '2.0')), float(E('T_IN', '1.0')); self.ready = False; self.q = np.zeros(n)

    def __call__(self, W, own, P, t):
        ts = t * DTT; sm = lambda x: 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0, 1))
        if ts < self.ta: self.q = sm(ts / self.ta) * self.qa
        else: self.ready = True; self.q = self.qa + sm((ts - self.ta) / self.tb) * (self.qb - self.qa)
        return F.acts_for(self.q, W)


class WrapRule:
    """the local wrap reflex (exact, scaffold): every joint below the touched segment keeps curling towards the touched side (RATE rad/s,
    up to the joint limit) until the segment it moves (or the next one) touches the object; then it holds. Gravity compensated."""
    def __init__(self, W, info, rate=float(E('RATE', '2.0'))):
        n = W.n; self.q = W.T.d.qpos[:n].copy(); self.info, self.rate = info, rate; self.done = np.zeros(n, bool); self.done[:info['seg'] + 1] = True

    def __call__(self, W, own, P, t):
        n = W.n; ks = W.contacts()
        for j in range(n):
            if not self.done[j] and (j in ks or (j + 1 < n and j + 1 in ks)): self.done[j] = True
        self.q = np.where(self.done, self.q, np.clip(self.q - self.info['side'] * self.rate * DTT, -tt.JMAX, tt.JMAX))
        return F.acts_for(self.q, W)


class Switch:
    """the scaffold: reach until the arm touches the object, keep reaching (pressing) for TP s while the touch school reads, then latch
    the feel and run the bend skill. info: 'guess' (touch school) | 'true' (the contacted segment nearest the base and its side) |
    'reach' (never switch). bend: 'cell' (tcomb_bend, frozen) | 'rule' (tentcomb.ScaleRule, exact)."""
    def __init__(self, W, seed, info='guess', bend=E('BEND', 'wrap'), wrap_factory=None):
        n = W.n; self.net = bend_net(seed); self.info, self.bendkind = info, bend
        self.wrap_factory = WrapRule if wrap_factory is None else wrap_factory
        if E('REACH', 'pose') == 'exact': self.reach = ExactReach(W)
        elif E('REACH') == 'hang': self.reach = HangReach(W)
        elif E('REACH', 'pose') == 'pose': self.reach = PoseReach(W)
        else: self.reach = F.FeelCell(reach_theta(seed), None); self.reach.tgt = W.obj_xz()
        self.school = FeelSchool(seed, n) if info == 'guess' else None; self.t_touch = None; self.bend = None; self.latched = None; self.last_true = None

    def __call__(self, W, own, P, t):
        g = self.school.step(W.skin(P)) if self.school else None; ks = W.contacts()
        if ks: self.last_true = true_contact(W, ks, P)
        if self.t_touch is None and ks and getattr(self.reach, 'ready', True): self.t_touch = t   # touches while still swinging into place do not count
        if self.bend is None and self.info != 'reach' and self.t_touch is not None and t - self.t_touch >= int(TP / DTT):
            self.latched = g if self.info == 'guess' else self.last_true
            self.bend = C.BendCell(self.net, self.latched) if self.bendkind == 'cell' else C.ScaleRule(self.latched) if self.bendkind == 'rule' else self.wrap_factory(W, self.latched)
        ar = self.reach(W, own, P, t)
        if self.bend is None: return ar
        ab = self.bend(W, own, P, t); n = W.n; g = (np.arange(n) > self.latched['seg']).astype(float)   # per joint: curl below the touch, reach above
        if E('UPPER', 'reach') == 'freeze':
            if not hasattr(self, 'qf'): self.qf = W.T.d.qpos[:n].copy()
            ar = F.acts_for(self.qf, W)
        if E('HANDOVER', 'joint') == 'all': g[:] = 1.0
        g2 = np.concatenate([g, g]); return g2 * ab + (1 - g2) * ar


def episode(p, n, make, record=False):
    W = World(p, n); ctl = make(W); T = W.T; nt = int(T_END / DTT); nd = int(T_DROP / DTT); nseg = np.zeros(nt); z = np.zeros(nt); tr = []; mind = 9.0
    for t in range(nt):
        if t == nd: W.drop_post()
        own, P = W.senses(); a = ctl(W, own, P, t); T.step(a, np.zeros(n), TICK); W.hold()
        nseg[t] = len(W.contacts()); z[t] = T.d.xpos[W.ob][2]; mind = min(mind, C.F.segdist(T.points(), W.obj_xz()) if hasattr(C.F, 'segdist') else 0)
        if record: tr.append((T.points().copy(), W.obj_xz(), W.obj_rot()))
    drop = W.z0 - z[-1]; touch_end = nseg[-10:].max() > 0
    out = dict(held=bool(drop < 0.10 and touch_end), caught=bool(drop < 0.5 and nseg[-1] > 0), touched=bool(nseg[:nd].max() > 0), drop=float(drop), launched=bool(z.max() > tt.BASEZ + 0.1),
               latched=getattr(ctl, 'latched', None) is not None)
    if record: out['trace'] = tr; out['world'] = W
    return out


def scaffold():
    """the hand-written scaffold (planned-pose reach + latch + wrap reflex) on 12 / 16 / 24 segments, true contact; 16 also with the
    touch school's guess (school seed 1) and with the trained bend cell instead of the wrap reflex"""
    from multiprocessing import Pool
    count = int(E('COUNT', '100')); ps = sample_objects(count, 31_000); jobs = []
    for n in (12, 16, 24): jobs.append((n, 'true', 'wrap'))
    jobs += [(16, 'guess', 'wrap'), (16, 'true', 'rule'), (16, 'true', 'cell'), (16, 'reach', 'wrap')]
    with Pool(int(E('PROCS', '4'))) as pool: rs = pool.map(_scaf, [(j, p) for j in jobs for p in ps])
    res = {}
    for i, j in enumerate(jobs):
        r = rs[i * count:(i + 1) * count]; key = f'n{j[0]}_{j[1]}_{j[2]}'
        res[key] = {k: float(np.mean([q[k] for q in r])) for k in ('held', 'caught', 'touched', 'launched')}; print(key, json.dumps(res[key]), flush=True)
    json.dump(dict(cfg=dict(count=count, seed=31_000, plead=E('PLEAD', '0.6'), up=E('UP', '0.15'), press_in=E('PRESS_IN', '0.05')), res=res), open(f'{OUT}/rfg_scaffold{E("TAG", "")}.json', 'w'), indent=1)


def _scaf(a):
    (n, info, bend), p = a; return {k: v for k, v in episode(p, n, lambda W: Switch(W, 1, info, bend)).items() if k != 'latched'}


def switch():
    seeds = [int(s) for s in E('SEEDS', '1,2,3').split(',')]; n = int(E('NSEG', '16')); ps = sample_objects(int(E('COUNT', '100')), 31_000); res = {}
    for s in seeds:
        for info in ('guess', 'true', 'reach'):
            r = [episode(p, n, lambda W: Switch(W, s, info)) for p in ps]; key = f'{info}_s{s}'
            res[key] = {k: float(np.mean([q[k] for q in r])) for k in ('held', 'touched', 'launched', 'latched')}; print(key, json.dumps(res[key]), flush=True)
    json.dump(res, open(f'{OUT}/rfg_switch{E("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'switch': switch, 'scaffold': scaffold}[sys.argv[1]]()
