"""Skills for the hanging tentacle (tentacle.py), each learned by one shared segment cell (owner 2026-12-03: "we don't need too much
passing down ... we can mimic an effective nerve system, let's go to skills"). So the commands and the target reach every cell
directly (a nerve to every segment, as VAR=bcast in tentcell.py, which learned in 3 of 3 where passing down learned in 0 of 3).
  SKILL=reach SEED=1 python tentskill.py                         train, then test -> runs/tskill_<skill>_<seed><tag>.npz, results/...json
  SKILL=grab SEED=1 INIT=runs/tskill_reach_1.npz TAG=_fromreach python tentskill.py      start from the reach cell
  python tentskill.py baselines                                  passive and a hand controller (below) -> results/tskill_baselines.json
One socket layout for every skill (unused sockets are 0), so cells can be compared, swapped and started from each other:
  own (6): bend / JMAX, tanh(bend speed / 5), angle from straight down (sin, cos), touch (tanh(force / 5)), own sucker on;
  neighbours (2M = 6): 3 numbers from the segment above, 3 from below (last tick);
  nerve, the same for every cell (5): target position from the base (x / L, z / L), tip minus target (x / L, z / L), grab command;
  local (2): the target seen from the end of this segment, along and across the segment (/ L);  bias.
Out: joint torque (tanh), sucker (on if > 0), 3 numbers up, 3 down. H = 12: 20 * 12 + 12 + 8 * 12 + 8 = 356 numbers for any n.
Skills (6 s episodes, a tick every 0.02 s, starting from a random bent, moving pose):
  reach  a target point that moves every 2 s (to a random reachable place: the tip position of a random pose with every joint
         within +-0.6 rad, kept 0.15 m below the ceiling). Score = - mean tip distance / L - 0.02 mean torque^2.
  grab   a ball (5 cm, 0.1 kg) rests on a post at a random reachable place; the tentacle starts nearly still, hanging; grab command on.
         Score = - 0.5 mean distance from the tentacle's surface to the ball / L + 2 * mean over the last 2 s of the ball's rise (clipped to [-0.1, 0.6] m)
         - 0.01 * share of suckers on. The target sockets point at the ball (wherever it is).
  lift   (school 1 of a split grab) the ball starts against the tip of a nearly still tentacle; score as grab.
  touch  (school 2) as grab, but score = - 0.5 mean distance / L + share of the last 3 s in contact with the ball - 2 if the ball
         ends more than 5 cm below where it started (knocked off).
  grabmix  grab where half the episodes start as lift (ball against the tip): the two schools put together.
Hand controller (the baseline, knows the physics): torque = gravity and stiffness compensation (MuJoCo's bias force + k q) + gear *
(kp * J^T (target - tip) - kd * J^T tip velocity) / L (J = the tip's Jacobian), clipped; for grab: reach the ball, all suckers on once anything touches it, then aim 0.5 m above
where it started. Env: SKILL, SEED, GENS (200), POP (64), K (4), N (8), INIT, TAG."""
import os, sys, json, time
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
E = os.environ.get
TPER = float(E('TPER', '2.0'))   # seconds per reach target (2026-12-05 design phase: 3.0)
M, TICK, SECS = 3, 10, 3 * TPER
H = int(E('H', '12'))
MUSC = int(E('MUSC', '0'))       # 1: an antagonist muscle pair per joint (tentacle.xml muscles=True): the cell gives two activations, not one torque
# HUB (owner 2026-12-04: "some layers of different scale of that control ... orchestration hubs along the tentacle"):
#   0 flat (nerve to every cell); 1 a hub every SEG segments, one shared hub net, updated every HT ticks (0.1 s): it reads the
#   mean senses of its segments and the target seen from its last segment, messages from the hubs above and below, and the nerve;
#   it sends its segments a command (C numbers), which replaces the nerve in their input; 2 the same, blind: the hub gets no
#   summary of its segments (only the nerve and the other hubs), the control for "more numbers" against "local orchestration".
HUB, SEG, HT, C, MH, HH = int(E('HUB', '0')), 4, 5, 4, 2, 8
# EYE=1 (owner 2026-12-04 "Yes!" to a test only a hub can do): segments feel only their own body and touch (their 'target seen from
#   this segment' sockets are zeroed); the target is seen by the hubs (from their last segment) and the nerve. HUB=2 then keeps the
#   hub's eye but zeroes the summary of its segments; a flat cell (HUB=0) gets only the nerve (the eye at the base).
EYE = int(E('EYE', '0'))
# RT=1 (owner 2026-12-04: "maybe a more sensitive and capable touch feedback?"): 6 more own senses per segment, from its contacts:
#   ball push across the segment (signed: which side), ball push along it, where along the segment the ball touches (0 base .. 1 end),
#   slip (ball sliding along the segment, signed), push from anything else (post, floor), ball contact (0/1). Old cells are padded
#   with zero weights for the new sockets, so they start out behaving exactly as before.
RT, LAD = int(E('RT', '0')), int(E('LAD', '0')); NOWN = 6 + 6 * RT + 4 * LAD   # LAD: 4 more own senses for the ladder (tentlad.py)
NI, NO = NOWN + 2 * M + (C if HUB else 5) + 2 + 1, 2 + MUSC + 2 * M
HI, HO = NOWN + 2 + 2 * MH + 5 + 1, C + 2 * MH
L = tt.LENGTH
DTT = TICK * 0.002


class Cell:
    n = NI * H + H + NO * H + NO

    @staticmethod
    def init(rng): return np.concatenate([rng.standard_normal(NI * H) * 0.4, np.zeros(H), rng.standard_normal(NO * H) * 0.3, np.zeros(NO)])

    @staticmethod
    def act(theta, X):
        i = NI * H; W1 = theta[:i].reshape(H, NI); b1 = theta[i:i + H]; j = i + H; W2 = theta[j:j + NO * H].reshape(NO, H); b2 = theta[j + NO * H:]
        return np.tanh(np.tanh(X @ W1.T + b1) @ W2.T + b2)


class Hub:
    n = HI * HH + HH + HO * HH + HO

    @staticmethod
    def init(rng): return np.concatenate([rng.standard_normal(HI * HH) * 0.4, np.zeros(HH), rng.standard_normal(HO * HH) * 0.3, np.zeros(HO)])

    @staticmethod
    def act(theta, X):
        i = HI * HH; W1 = theta[:i].reshape(HH, HI); b1 = theta[i:i + HH]; j = i + HH; W2 = theta[j:j + HO * HH].reshape(HO, HH); b2 = theta[j + HO * HH:]
        return np.tanh(np.tanh(X @ W1.T + b1) @ W2.T + b2)


def pad_rt(theta):
    """a brain with the 6 basic own senses -> these sizes (RT, LAD), zero weights from the new own senses (cell, and hub if any)"""
    x = NOWN - 6; ni0 = NI - x; cn0 = ni0 * H + H + NO * H + NO; W1 = theta[:ni0 * H].reshape(H, ni0)
    cell = np.concatenate([np.insert(W1, [6] * x, 0.0, axis=1).ravel(), theta[ni0 * H:cn0]])
    if not HUB: assert len(theta) == cn0; return cell
    hi0 = HI - x; hub = theta[cn0:]; V1 = hub[:hi0 * HH].reshape(HH, hi0)
    return np.concatenate([cell, np.insert(V1, [6] * x, 0.0, axis=1).ravel(), hub[hi0 * HH:]])


def brain_init(rng): return np.concatenate([Cell.init(rng)] + ([Hub.init(rng)] if HUB else []))


def sample_target(rng, n):
    for _ in range(100):
        a = np.cumsum(rng.uniform(-0.6, 0.6, n) * 8 / n); sl = L / n
        p = np.array([0.0, tt.BASEZ]) + sl * np.array([-np.sin(a).sum(), -np.cos(a).sum()])
        if p[1] < tt.BASEZ - 0.15: return p
    return np.array([0.0, tt.BASEZ - L])


RMIN, RMAX = float(E('RMIN', '0.3')), float(E('RMAX', '1.55'))   # practised distances (2026-12-05: 0.55-1.3, the rest held out)
NREL = int(E('NREL', '0'))   # 1: the nerve carries only tip-minus-target (relative), not the target's position from the base
RADIAL = int(E('RADIAL', '0'))   # owner 2026-12-04 22:37: control arm, the single cell on targets spread by radius (as tentbody.radial_target)
if RADIAL:
    def sample_target(rng, n):
        for _ in range(100):
            r = rng.uniform(RMIN, RMAX); a = rng.uniform(-1.4, 1.4); p = np.array([r * np.sin(a), tt.BASEZ - r * np.cos(a)])
            if p[1] < tt.BASEZ - 0.15: return p
        return np.array([0.0, tt.BASEZ - 1.0])


BALL = ('grab', 'lift', 'touch', 'grabmix', 'land', 'wrap', 'alift', 's2', 's3', 's4')
# Grab schools (owner 2026-12-04: "We need to break this down into simple schools again" ... "just reward the brain that achieves each"):
#   land   the ball is fixed in place (it cannot be knocked off); score: tip region (last quarter) touching it, with a sucker on that touches
#   wrap   ball fixed; score: 2 or more segments touching it at once
#   alift  lift from any hold: the ball starts stuck at the tip or beside the last segment, the tentacle in a random bent pose
#   s2 = land + wrap, s3 = + alift, s4 = + grab (the real post): each school keeps practising the ones before (one per episode)
# CLAP=1 (owner 2026-12-04, the "clap for trying" note: graded credit for getting warmer, no booing): ball score = - 0.5 closest approach / L
#   + 0.3 any touch + 0.3 share of time with tip and sucker on the ball + 0.3 most segments on it at once (/3, up to 3)
#   + 2 * the best lift held for 0.5 s at any moment (clipped to [0, 0.6] m), no penalty for dropping it.
# THERMO=1: ES step size thermostat: no gain in the 10-generation check twice in a row -> sigma * 1.5 (up to 0.4); a gain -> * 0.7 (down to 0.05).
CLAP, THERMO = int(E('CLAP', '0')), int(E('THERMO', '0'))
ALS = float(E('ALS', '0.12'))   # alift: spread of the bent start pose (rad per joint at n = 8)
MIX = {'s2': ('land', 'wrap'), 's3': ('land', 'wrap', 'alift'), 's4': ('land', 'wrap', 'alift', 'grab')}


class World:
    def __init__(self, skill, seed, n=8):
        self.rng = np.random.default_rng(int(seed)); self.skill, self.n = skill, n; self.ball = skill in BALL
        self.stuck = skill in ('lift', 'alift') or (skill == 'grabmix' and self.rng.random() < 0.5)   # ball starts against the tip
        self.fixed = skill in ('land', 'wrap')
        if self.stuck:
            self.rb = 0.05; T0 = tt.Tentacle(n, floor=False)
            for _ in range(30):
                q0 = self.rng.normal(0, ALS if skill == 'alift' else 0.05, n) * 8 / n; T0.reset(q0); P0 = T0.points(); a = np.cumsum(q0)[-1]
                if skill == 'alift' and self.rng.random() < 0.5:   # beside the last segment, on either side
                    side = self.rng.choice([-1.0, 1.0]); b = (P0[-2] + P0[-1]) / 2 + side * (tt.radii(n)[-1] + self.rb - 0.002) * np.array([np.cos(a), -np.sin(a)])
                else: b = P0[-1] + (tt.R1 + self.rb - 0.002) * np.array([-np.sin(a), -np.cos(a)])
                if b[1] > 0.2 and segdist(P0, b, n) > self.rb - 0.006: break
            self.ball0 = b.copy()
            self.T = tt.Tentacle(n, muscles=bool(MUSC), floor=True, food=[(b[0], b[1], self.rb, 0.1)], pedestal=(b[0], b[1] - self.rb))
            self.bid = mujoco.mj_name2id(self.T.m, mujoco.mjtObj.mjOBJ_BODY, 'f0'); T = self.T; T.reset(q0); mujoco.mj_forward(T.m, T.d)
            self.bg = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'fg0'); self.tg = set(T.gid.tolist()); self.ballz0 = float(T.d.xpos[self.bid][2]); return
        if self.ball:
            b = sample_target(self.rng, n); self.rb = 0.05
            b[1] = max(b[1], 0.25); self.ball0 = b.copy()
            self.T = tt.Tentacle(n, muscles=bool(MUSC), floor=True, food=[(b[0], b[1], self.rb, 0.1)], pedestal=(b[0], b[1] - self.rb))
            self.bid = mujoco.mj_name2id(self.T.m, mujoco.mjtObj.mjOBJ_BODY, 'f0')
        else:
            self.T = tt.Tentacle(n, muscles=bool(MUSC), floor=False); self.targets = [sample_target(self.rng, n) for _ in range(3)]
        T = self.T; q0 = self.rng.normal(0, 0.25 if not self.ball else 0.05, n) * 8 / n   # grab starts nearly still, or the swing knocks the ball off
        if self.ball:     # do not start inside the ball: retry the start pose until no contact
            for _ in range(20):
                T.reset(q0);
                if T.d.ncon == 0 or all(T.m.geom_bodyid[c.geom1] != self.bid and T.m.geom_bodyid[c.geom2] != self.bid for c in T.d.contact[:T.d.ncon]): break
                q0 = self.rng.normal(0, 0.25, n) * 8 / n
        T.reset(q0); T.d.qvel[:n] = self.rng.normal(0, 0.5 if not self.ball else 0.0, n); mujoco.mj_forward(T.m, T.d)
        if self.ball: self.bg = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'fg0'); self.tg = set(T.gid.tolist())
        self.ballz0 = float(T.d.xpos[self.bid][2]) if self.ball else 0.0
        if self.fixed: jn = T.m.body_jntadr[self.bid]; self.qa, self.va = T.m.jnt_qposadr[jn], T.m.jnt_dofadr[jn]; self.bq0 = T.d.qpos[self.qa:self.qa + 7].copy()

    def target(self, t):
        if self.ball: return self.T.d.xpos[self.bid][[0, 2]].copy()
        return self.targets[min(2, int(t * DTT // TPER))]

    def rich(self, P, a):
        T, n = self.T, self.n; R = np.zeros((n, 6))
        if T.d.ncon == 0: return R
        u = np.stack([-np.sin(a), -np.cos(a)], 1); w = np.stack([np.cos(a), -np.sin(a)], 1); seg = np.hypot(*(P[1:] - P[:-1]).T)
        c6 = np.zeros(6); vb = np.zeros(6); vs = np.zeros(6); fb = np.zeros((n, 2)); fo = np.zeros(n); pos = np.zeros(n); slip = np.zeros(n); hit = np.zeros(n)
        bg = getattr(self, 'bg', -1)
        for i in range(T.d.ncon):
            c = T.d.contact[i]
            for me, other, sg in ((c.geom1, c.geom2, -1.0), (c.geom2, c.geom1, 1.0)):
                j = np.nonzero(T.gid == me)[0]
                if not len(j): continue
                k = j[0]; mujoco.mj_contactForce(T.m, T.d, i, c6); f = sg * (c.frame.reshape(3, 3).T @ c6[:3])[[0, 2]]   # force on this segment
                if other == bg:
                    fb[k] += [f @ u[k], f @ w[k]]; hit[k] = 1.0; pos[k] = np.clip((c.pos[[0, 2]] - P[k]) @ u[k] / seg[k], 0, 1)
                    mujoco.mj_objectVelocity(T.m, T.d, mujoco.mjtObj.mjOBJ_BODY, self.bid, vb, 0); mujoco.mj_objectVelocity(T.m, T.d, mujoco.mjtObj.mjOBJ_BODY, T.bid[k], vs, 0)
                    r = c.pos - T.d.xipos[T.bid[k]]; vp = vs[3:] + np.cross(vs[:3], r); slip[k] = np.tanh(((vb[3:] - vp)[[0, 2]] @ u[k]) / 0.2)
                elif other not in T.gid: fo[k] += np.hypot(*f)
        R[:, 0] = np.tanh(fb[:, 1] / 5); R[:, 1] = np.tanh(fb[:, 0] / 5); R[:, 2] = pos; R[:, 3] = slip; R[:, 4] = np.tanh(fo / 5); R[:, 5] = hit
        return R

    def senses(self, tgt, g):
        T, n = self.T, self.n; q, v = T.d.qpos[:n], T.d.qvel[:n]; a = np.cumsum(q); P = T.points()
        touch = np.zeros(n) if T.d.ncon == 0 else np.tanh(T.touch() / 5); suck = (T.d.ctrl[T.na:T.na + n] > 0.5).astype(float)
        own = np.stack([q / tt.JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), touch, suck], 1)
        if RT: own = np.concatenate([own, self.rich(P, a)], 1)
        nerve = np.array([tgt[0] / L, (tgt[1] - tt.BASEZ) / L, (P[-1, 0] - tgt[0]) / L, (P[-1, 1] - tgt[1]) / L, g])
        if NREL: nerve[:2] = 0.0
        d = tgt[None, :] - P[1:]; u = np.stack([-np.sin(a), -np.cos(a)], 1); w = np.stack([np.cos(a), -np.sin(a)], 1)
        loc = np.stack([(d * u).sum(1), (d * w).sum(1)], 1) / L
        return own, nerve, loc, P


class CellCtl:
    def __init__(self, theta, n):
        self.theta, self.n = theta[:Cell.n], n; self.up = np.zeros((n, M)); self.down = np.zeros((n, M))
        if HUB: self.ht = theta[Cell.n:]; nh = n // SEG; self.hup = np.zeros((nh, MH)); self.hdown = np.zeros((nh, MH)); self.cmd = np.zeros((nh, C)); assert n % SEG == 0

    def __call__(self, W, own, nerve, loc, P, t):
        n = self.n; above = np.zeros((n, M)); below = np.zeros((n, M)); above[1:] = self.down[:-1]; below[:-1] = self.up[1:]
        if HUB:
            if t % HT == 0:
                nh = n // SEG; summ = own.reshape(nh, SEG, NOWN).mean(1); hloc = loc[SEG - 1::SEG]
                if HUB == 2: summ = np.zeros_like(summ); hloc = hloc if EYE else np.zeros_like(hloc)
                ha = np.zeros((nh, MH)); hb = np.zeros((nh, MH)); ha[1:] = self.hdown[:-1]; hb[:-1] = self.hup[1:]
                ho = Hub.act(self.ht, np.concatenate([summ, hloc, ha, hb, np.repeat(nerve[None], nh, 0), np.ones((nh, 1))], 1))
                self.cmd, self.hup, self.hdown = ho[:, :C], ho[:, C:C + MH], ho[:, C + MH:]
            top = np.repeat(self.cmd, SEG, 0)
        else: top = np.repeat(nerve[None], n, 0)
        X = np.concatenate([own, above, below, top, loc * (0 if EYE else 1), np.ones((n, 1))], 1)
        o = Cell.act(self.theta, X); j = 2 + MUSC; self.up, self.down = o[:, j:j + M], o[:, j + M:]
        if MUSC: return np.concatenate([(o[:, 0] + 1) / 2, (o[:, 1] + 1) / 2]), (o[:, 2] > 0).astype(float)
        return o[:, 0], (o[:, 1] > 0).astype(float)


class HandCtl:
    """gravity compensation + Jacobian-transpose spring to the target + damping; grab: suckers on at contact, then lift."""
    def __init__(self, kp, kd, n): self.kp, self.kd, self.n, self.held = kp, kd, n, False; self.jp = None

    def __call__(self, W, own, nerve, loc, P, t):
        T, n = W.T, self.n; m, d = T.m, T.d
        if self.jp is None: self.jp = np.zeros((3, m.nv)); self.jr = np.zeros((3, m.nv)); self.gear = m.actuator_gear[:n, 0].copy()
        tgt = W.target(t)
        if W.ball and W.skill != 'touch':
            if own[:, 4].max() > 0.05 and self.held is False: self.held = True
            if self.held: tgt = W.ball0 + np.array([0.0, 0.5])
        tip = np.array([P[-1, 0], 0.0, P[-1, 1]]); mujoco.mj_jac(m, d, self.jp, self.jr, tip, T.bid[-1])
        J = self.jp[:, :n]; e = np.array([tgt[0] - P[-1, 0], 0.0, tgt[1] - P[-1, 1]]); vt = J @ d.qvel[:n]
        tau = d.qfrc_bias[:n] + m.jnt_stiffness[:n] * d.qpos[:n] + self.gear * (self.kp * (J.T @ e) - self.kd * (J.T @ vt)) / L
        return np.clip(tau / self.gear, -1, 1), np.full(n, 1.0 if self.held else 0.0)


def segdist(P, p, n):
    """distance from point p to the tentacle's surface (segments as capsules with their radii)"""
    a, b = P[:-1], P[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / (ab * ab).sum(1), 0, 1); c = a + t[:, None] * ab
    return float(np.min(np.hypot(*(p - c).T) - tt.radii(n)))


def episode(skill, ctl, seed, n=8, record=False):
    if skill in MIX: return episode(MIX[skill][int(seed) % len(MIX[skill])], ctl, seed, n, record)
    W = World(skill, seed, n); T = W.T; nt = int(SECS / DTT); dist = np.zeros(nt); rise = np.zeros(nt); con = np.zeros(nt, bool); tq2 = 0.0; sk = 0.0; tr = []
    tipatt = np.zeros(nt, bool); tipc = np.zeros(nt, bool); nseg = np.zeros(nt); gidx = {g: k for k, g in enumerate(T.gid)} if W.ball else {}
    g = 1.0 if skill in BALL else 0.0
    for t in range(nt):
        tgt = W.target(t); own, nerve, loc, P = W.senses(tgt, g); u, s = ctl(W, own, nerve, loc, P, t)
        T.step(u, s, TICK)
        if W.fixed: T.d.qpos[W.qa:W.qa + 7] = W.bq0; T.d.qvel[W.va:W.va + 6] = 0.0; mujoco.mj_forward(T.m, T.d)
        P = T.points(); tgt = W.target(t)
        if W.ball:
            dist[t] = max(0.0, segdist(P, tgt, n) - W.rb); rise[t] = T.d.xpos[W.bid][2] - W.ballz0
            ks = {gidx[c.geom2] for c in T.d.contact[:T.d.ncon] if c.geom1 == W.bg and c.geom2 in gidx} | {gidx[c.geom1] for c in T.d.contact[:T.d.ncon] if c.geom2 == W.bg and c.geom1 in gidx}
            con[t] = bool(ks); nseg[t] = len(ks); tip = [k for k in ks if k >= n - max(1, n // 4)]; tipc[t] = bool(tip); tipatt[t] = any(s[k] > 0.5 for k in tip)
        else: dist[t] = np.hypot(*(P[-1] - tgt))
        tq2 += np.mean(u ** 2); sk += np.mean(s)
        if record: tr.append((P.copy(), tgt.copy(), s.copy()))
    last = int(2.0 / DTT)
    l3 = int(3.0 / DTT)
    if skill == 'land': score = -0.5 * dist.mean() / L + tipatt[-l3:].mean() + 0.5 * tipc[-l3:].mean()
    elif skill == 'wrap': score = -0.5 * dist.mean() / L + (nseg[-l3:] >= 2).mean() + 0.5 * (np.minimum(nseg[-l3:], 3) / 3).mean()
    elif CLAP and W.ball:
        k = int(0.5 / DTT); best = np.convolve(rise, np.ones(k) / k, 'valid').max()
        score = -0.5 * dist.min() / L + 0.3 * con.any() + 0.3 * tipatt.mean() + 0.3 * min(nseg.max(), 3) / 3 + 2 * np.clip(best, 0, 0.6) - 0.01 * sk / nt
    elif skill == 'touch': score = -0.5 * dist.mean() / L + con[-int(3.0 / DTT):].mean() - 2.0 * (rise[-last:].mean() < -0.05)
    elif W.ball: score = -0.5 * dist.mean() / L + 2 * np.clip(rise[-last:], -0.1, 0.6).mean() - 0.01 * sk / nt
    else: score = -dist.mean() / L - 0.02 * tq2 / nt
    out = dict(score=float(score), dist=dist, rise=rise, con=con, tipatt=tipatt, nseg=nseg)
    if record: out['trace'] = tr; out['world'] = W
    return out


def tests(skill, mk, n=8, nep=40):
    r = [episode(skill, mk(n), 400_000 + s, n) for s in range(nep)]; per = int(TPER / DTT); out = dict(score=float(np.mean([q['score'] for q in r])), n=nep)
    if skill == 'reach':
        D = np.array([q['dist'] for q in r]).reshape(nep, 3, per); end = D[:, :, -per // 4:].mean(2)
        out.update(end_dist_cm=float(100 * end.mean()), within_10cm=float((end < 0.10).mean()), within_5cm=float((end < 0.05).mean()),
                   time_to_10cm=float(np.mean([(np.argmax(x < 0.10) if (x < 0.10).any() else per) * DTT for x in D.reshape(-1, per)])))
    else:
        R = np.array([q['rise'] for q in r]); D = np.array([q['dist'] for q in r])
        C = np.array([q['con'] for q in r]); out.update(touched=float(C.any(1).mean()), lifted_15cm=float((R[:, -per // 4:].mean(1) > 0.15).mean()), mean_rise_end=float(R[:, -per // 4:].mean()),
                   dropped=float((R[:, -per // 4:].mean(1) < -0.1).mean()), contact_last_2s=float(C[:, -per:].mean()),
                   tip_attached_last_3s=float(np.mean([q['tipatt'][-int(3.0 / DTT):].mean() for q in r])), two_segments_last_3s=float(np.mean([(q['nseg'][-int(3.0 / DTT):] >= 2).mean() for q in r])))
    return out


def baselines(skills=('reach', 'grab'), out='tskill_baselines'):
    res = {}
    for skill in skills:
        res[f'{skill}_passive'] = tests(skill, lambda n: (lambda W, *a: (np.zeros(n), np.zeros(n))))
        best = None
        for kp in (5, 10, 20, 40):
            for kd in (1, 3, 10):
                s = np.mean([episode(skill, HandCtl(kp, kd, 8), 330_000 + j)['score'] for j in range(12)])
                if best is None or s > best[0]: best = (s, kp, kd)
        res[f'{skill}_hand'] = dict(kp=best[1], kd=best[2], **tests(skill, lambda n: HandCtl(best[1], best[2], n)))
        res[f'{skill}_hand_n16'] = tests(skill, lambda n: HandCtl(best[1], best[2], n), n=16)
        print(skill, json.dumps({k: v for k, v in res.items() if k.startswith(skill)}), flush=True)
    json.dump(res, open(f'{HERE}/results/{out}.json', 'w'), indent=1)


def main():
    skill, seed, gens, pop, K, n, tag = E('SKILL', 'reach'), int(E('SEED', '1')), int(E('GENS', '200')), int(E('POP', '64')), int(E('K', '4')), int(E('N', '8')), E('TAG', '')
    name = f'tskill_{skill}_{seed}{"_musc" if MUSC else ""}{["", "_hub", "_hubblind"][HUB]}{f"_h{H}" if H != 12 else ""}{"_eye" if EYE else ""}{"_rt" if RT else ""}{"_radial" if RADIAL else ""}{"_clap" if CLAP else ""}{"_thermo" if THERMO else ""}{tag}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    sigma, lr = 0.1, 0.03; rng = np.random.default_rng(seed + 8100 + {'reach': 0, 'grab': 40, 'lift': 60, 'touch': 80, 'grabmix': 100, 'land': 120, 'wrap': 140, 'alift': 160, 's2': 180, 's3': 200, 's4': 220}[skill] + (7 if tag else 0)); theta = brain_init(rng); nn = len(theta)
    if E('INIT', ''): theta = np.load(f"{HERE}/{E('INIT')}")['theta'].copy()
    if RT and len(theta) != nn: theta = pad_rt(theta)
    cfg = dict(clap=CLAP, thermo=THERMO, rt=RT, eye=EYE, hub=HUB, musc=MUSC, skill=skill, seed=seed, gens=gens, pop=pop, K=K, n=n, H=H, M=M, nparams=nn, init=E('INIT', '')); print(json.dumps(cfg), flush=True)
    mom, v, b1, b2, hist, t0 = np.zeros(nn), np.zeros(nn), 0.9, 0.999, [], time.time(); ck = f'{HERE}/runs/{name}_last.npz'; g0 = 0
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); theta, mom, v, g0, hist = z['theta'], z['mom'], z['v'], int(z['gen']), list(z['hist']); rng.bit_generator.state = z['rng'].item(); print('resumed at', g0, flush=True)
        if 'sigma' in z: sigma = float(z['sigma'])
    tbest, stale = (max(h['score'] for h in hist) if hist else -1e9), 0
    for gen in range(g0, gens + 1):
        if gen % 10 == 0:
            s = float(np.mean([episode(skill, CellCtl(theta, n), 100_000 + j, n)['score'] for j in range(16)]))
            if THERMO and (not hist or hist[-1]['gen'] != gen):
                if not hist: tbest = s
                elif s > tbest + 1e-3: tbest, stale, sigma = s, 0, max(0.05, sigma * 0.7)
                else:
                    stale += 1
                    if stale >= 2: sigma, stale = min(0.4, sigma * 1.5), 0
            if not hist or hist[-1]['gen'] != gen: hist.append(dict(gen=gen, score=s, sigma=sigma))
            np.savez(ck[:-4] + '_tmp.npz', theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object), sigma=sigma); os.replace(ck[:-4] + '_tmp.npz', ck)
            print(f'gen {gen:4d}  score {s:7.3f}  sigma {sigma:.3f}  {time.time() - t0:5.0f}s', flush=True)
        elif gen % 10 != 0: np.savez(ck[:-4] + '_tmp.npz', theta=theta, mom=mom, v=v, gen=gen, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object), sigma=sigma); os.replace(ck[:-4] + '_tmp.npz', ck)   # every generation (2026-12-05): runs survive being stopped
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, nn)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); gseed = seed * 1_000_000 + gen * 10
        F = np.array([np.mean([episode(skill, CellCtl(th, n), gseed + j, n)['score'] for j in range(K)]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); mom = b1 * mom + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (mom / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta, skill=skill)
    out = {f'n{n}': tests(skill, lambda n_: CellCtl(theta, n_), n=n), 'n16': tests(skill, lambda n_: CellCtl(theta, n_), n=16)}
    if skill in MIX or skill in ('land', 'wrap', 'alift'):
        for sub in ('land', 'wrap', 'alift', 'grab'): out[f'{sub}_n8'] = tests(sub, lambda n_: CellCtl(theta, n_), n=n)
    if skill in ('grabmix', 'touch'): out['grab_n8'] = tests('grab', lambda n_: CellCtl(theta, n_), n=n)
    if skill in ('grabmix', 'touch'): out['lift_n8'] = tests('lift', lambda n_: CellCtl(theta, n_), n=n)
    if skill in BALL and skill != 'touch': out['n8_suckers_off'] = tests(skill, lambda n_: (lambda c: (lambda *a: (c(*a)[0], np.zeros(n_))))(CellCtl(theta, n_)))
    json.dump(dict(config=cfg, history=hist, test=out, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name}: ' + json.dumps(out) + f'; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'baselines': baselines()
    elif len(sys.argv) > 1 and sys.argv[1] == 'baselines2': baselines(('lift', 'touch'), 'tskill_baselines2')
    else: main()


def anim(skill, runs, path, n=8, seed=400_003):
    """runs: list of (label, npz path | 'hand' | 'passive'[, n segments[, muscles 0/1]]). Side view GIF, same world for all."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    bl = json.load(open(f'{HERE}/results/tskill_baselines.json')); R = []
    for run in runs:
        lab, f = run[:2]; nn = run[2] if len(run) > 2 else n
        if len(run) > 3: globals()['MUSC'] = run[3]; globals()['NO'] = 2 + run[3] + 2 * M   # mix motor and muscle cells in one GIF
        if len(run) > 4:   # (..., hub 0/1/2, H): mix hub and flat cells in one GIF
            g = globals(); g['HUB'], g['H'] = run[4], run[5]; g['NI'] = NOWN + 2 * M + (C if run[4] else 5) + 2 + 1
            Cell.n = g['NI'] * g['H'] + g['H'] + g['NO'] * g['H'] + g['NO']
        if f == 'passive': c = lambda W, *a, nn=nn: (np.zeros(nn), np.zeros(nn))
        elif f == 'hand': c = HandCtl(bl[f'{skill}_hand']['kp'], bl[f'{skill}_hand']['kd'], nn)
        else: c = CellCtl(np.load(f'{HERE}/{f}')['theta'], nn)
        R.append((lab, episode(skill, c, seed, nn, record=True), nn))
    k = len(R); fig, axs = plt.subplots(1, k, figsize=(2.6 * k, 3.3)); axs = np.atleast_1d(axs); nt = len(R[0][1]['trace'])
    def draw(i):
        for ax, (lab, r, n) in zip(axs, R):
            ax.clear(); P, tgt, s = r['trace'][i]; W = r['world']; ax.fill_between([-1.8, 1.8], tt.BASEZ + 0.06, tt.BASEZ + 0.2, color='0.3')
            if skill in BALL:
                ax.add_patch(plt.Rectangle((W.ball0[0] - 0.04, 0), 0.08, W.ball0[1] - W.rb, color='0.6')); ax.add_patch(plt.Circle(tgt, W.rb, color=(0.3, 0.7, 0.3)))
            else: ax.plot(*tgt, 'x', color='g', ms=9, mew=2)
            for j in range(n): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=(0.55, 0.2, 0.75) if s[j] > 0.5 else (0.75, 0.35, 0.55), lw=1.5 + 8 * tt.radii(n)[j] / tt.R0, solid_capstyle='round')
            ax.set_xlim(-1.8, 1.8); ax.set_ylim(0, tt.BASEZ + 0.2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
            ex = f'tip {100 * r["dist"][i]:.0f} cm' if skill == 'reach' else f'ball rise {100 * r["rise"][i]:+.0f} cm'
            ax.set_title(f'{lab}\nt {i * DTT:.1f} s   {ex}', fontsize=7)
    a = FuncAnimation(fig, draw, frames=range(0, nt, 2)); a.save(path, writer=PillowWriter(fps=25)); return path
