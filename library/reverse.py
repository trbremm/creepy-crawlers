"""Reversing as a strategy (owner 2026-12-09: "a school to train the bugs to understand the limitations on their bodies to not only rely
on turning, reversing should be a strategy to get out of tight corners, or make tight turns. No hand written rules unless to scaffold").

The board under test is the long library bug that turns by bending (library/bendsteer.py ARM=joint, legs hear no steer). Its gear can
now change while it walks: compose.Brain's 'reverse' (each leg mirrored front to back: an operation, no part) is switched by a GEAR part.
The bending board already handles either direction (the odometer runs backwards and the tail joint leads). Measured (LOG 2026-12-09
reverse design): with the same steer the heading turns the same way forward and backward, so a reversing bug that keeps its seek steer
keeps swinging its head towards the target: a three-point turn needs no new steer rule. The eyes stay at the head.

Scenes (one target item each, eaten within 1.5 m of the head, episode up to TMAX s):
  tight   open ground; the target 2.5-4.5 m away at 80-130 degrees to one side (inside the long body's turning circle)
  wall    a long log across the way 1-1.8 m ahead; the target behind, to one side
  pocket  a U-shaped crevice (inner width 2.8-3.6 m: the legs span 2.6 m, the head's turning circle 3.6-4.4 m), nose in, 3-6 m deep;
          the target outside, beside and behind the opening
  wedge   a V of two logs (opening 40-80 degrees, 5-8 m long), nose near the apex; the target outside beside the open end
Gear policies return (gear, k): gear < 0 walks backwards; k scales the seek steer the bending board hears while backing (1 = as is).
  python library/reverse.py scenes ARM=fwd|hand|cell:<name> NS=12 N=24     -> library/results/reverse/scenes_<arm>_ns<NS>.json"""
import os, sys, json, time, math, copy
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('ARM', 'joint'); _ARM_ENV = os.environ['ARM']; os.environ['ARM'] = 'joint'      # bendsteer reads ARM at import: always the bend board
import bendsteer as BS
os.environ['ARM'] = _ARM_ENV
import lib, compose as CP, port as PT
import bug as BG, milli as M, crawl as C, seek as SK, world as WD
import importlib.util as _iu
_sp = _iu.spec_from_file_location('antscan', os.path.join(HERE, 'antscan.py')); AS = _iu.module_from_spec(_sp); _sp.loader.exec_module(AS)
torch.set_num_threads(1)
OUT = os.path.join(HERE, 'results', 'reverse'); os.makedirs(OUT, exist_ok=True)
BEND = os.environ.get('BEND', 'joint')                           # the bend board: joint (relay pieces, PR 62, the board the gear was schooled on) or leaky (FOLLOW cell, the toy's since 12-09 09:08)
TMAX = float(os.environ.get('TMAX', '30')); VNORM = 2.0          # forward speed sense: smoothed over the gait (0.5 s), scaled by the straight walking speed (~2 m/s)


# ------------------------------------------------------------------ scenes
def ray(rng, side, d=None, lat=None):
    """a target the eyes can see (95-125 degrees to one side): d metres away, or as far as it takes to be `lat` metres to the side"""
    a = np.deg2rad(rng.uniform(95, 125)); d = d if d is not None else lat / np.sin(a); return d * np.array([np.cos(a), side * np.sin(a)])


def wall(p0, p1, r=0.3, step=0.4):
    n = max(2, int(np.hypot(*(p1 - p0)) / step) + 1); return [(x, y, r) for x, y in np.linspace(p0, p1, n)]


def scene(kind, rng, ns):
    """-> world, target (2,). The bug's frame: head point at the origin facing +x, body along -x (length ns * SEG).
    The target is always where the two eyes can see it (95-125 degrees to one side in the walled scenes), and there it lies beyond the
    walls: the way out is backwards."""
    side = rng.choice([-1, 1]); posts = []
    if kind == 'tight':                                                # open ground, target inside the turning circle
        d, a = rng.uniform(2.5, 4.5), np.deg2rad(rng.uniform(80, 130)) * side; tgt = d * np.array([np.cos(a), np.sin(a)])
    elif kind == 'wall':                                               # a long log across the way, close ahead; target behind to one side
        x0 = rng.uniform(1.0, 1.8); posts += wall(np.array([x0, -12.0]), np.array([x0, 12.0])); tgt = ray(rng, side, rng.uniform(3.0, 6.0))
    elif kind == 'pocket':                                             # a U-shaped crevice (inner width 2.8-3.6 m), nose in, open behind
        w = rng.uniform(2.8, 3.6) / 2 + 0.3; x0 = rng.uniform(0.8, 1.6); back = -rng.uniform(3.0, 6.0)
        posts += wall(np.array([x0, -w]), np.array([x0, w]))
        for s in (1, -1): posts += wall(np.array([x0, s * w]), np.array([back, s * w]))
        tgt = ray(rng, side, lat=w + rng.uniform(2.0, 4.5))
    elif kind == 'wedge':                                              # a V of two logs (opening 40-80 degrees), nose near the apex
        op = np.deg2rad(rng.uniform(40, 80)); ap = np.array([rng.uniform(1.0, 2.0), 0.0]); Lw = rng.uniform(5.0, 8.0)
        ends = [ap + Lw * np.array([-np.cos(op / 2), s * np.sin(op / 2)]) for s in (1, -1)]
        for q in ends: posts += wall(ap, q)
        tgt = ray(rng, side, lat=abs(ends[0][1]) + rng.uniform(1.5, 4.0))
    else: raise ValueError(kind)
    th = rng.uniform(-0.15, 0.15); c, s = np.cos(th), np.sin(th); Rm = np.array([[c, -s], [s, c]])        # small random turn of the whole scene
    P = np.array(posts, float).reshape(-1, 3); P[:, :2] = P[:, :2] @ Rm.T; tgt = Rm @ tgt
    return AS.WoodWorld(P.tolist()), tgt


# ------------------------------------------------------------------ the bug with a gear
class Bug:
    """the bending library bug (bendsteer board, legs no steer) whose direction can change every tick"""
    def __init__(self, bug, ns, world, seed):
        self.ns = ns; self.e = e = M.Millipede(ns); e.reset(seed); e.world = world
        self.br = BS.brain(bug, ns, False); self.bd = BS.Bender(BEND, ns - 1); self.vf = 0.0; self.vs = 0.0; self.om = 0.0; self.gear = 1.0
        c, _ = e.shape(); e.pos = -np.array([M.SEG / 2, 0.0]) - 0 * c[0]          # head point at the origin, facing +x

    def head(self):
        c, _ = self.e.shape(); return self.e.to_world(c[0] + np.array([M.SEG / 2, 0]))

    def senses(self, tgt):
        e = self.e; h = self.head(); eye = SK.eyes(h, e.th, tgt if tgt.ndim == 2 else tgt[None]); fl = AS.feel(h, e.th, e.world.posts, np.array([AS.BASE_ANG, -AS.BASE_ANG]))
        return h, eye, fl

    def step(self, eye, gear, k=1.0):
        """gear > 0 forward, < 0 backward (the mirror operation on the legs is switched by the sign); k: steer scale while backing"""
        e = self.e; self.gear = 1.0 if gear >= 0 else -1.0; self.br.spec['reverse'] = self.gear < 0
        act, s0 = self.br.step(eye, e.a, e.h, e.side, e.sg)
        _, _, _, body, info = e.step(act, self.bd.act(s0 * (k if self.gear < 0 else 1.0), e.b, self.vf))
        self.vf, self.om = float(body[0]), float(body[2]); self.vs += (self.vf - self.vs) * C.DT / 0.5; self.s0 = s0; return s0


# ------------------------------------------------------------------ gear policies
class Fwd:
    def __call__(self, o): return 1.0, 1.0


class Hand:
    """scaffold only (never shipped): back up for REV_T s when blocked (touching ahead and slow for 0.5 s) or when the steer has been
    saturated for 2.5 s with the target still to the side (a turn the body cannot make)"""
    def __init__(self):
        self.rev_t, self.rsteer = float(os.environ.get('REV_T', '3.0')), float(os.environ.get('RSTEER', '0')); self.left = 0; self.blk = 0; self.sat = 0
    def __call__(self, o):
        if self.left > 0: self.left -= 1; return -1.0, self.rsteer
        self.blk = self.blk + 1 if (o['touch'] > 0.3 and o['vf'] < 0.15) else 0
        self.sat = self.sat + 1 if abs(o['s']) > 0.6 else 0
        if self.blk * C.DT > 0.5 or self.sat * C.DT > 2.5: self.left = int(self.rev_t / C.DT); self.blk = self.sat = 0; return -1.0, self.rsteer
        return 1.0, 1.0


class Tire:
    """habituation (owner 12-09 15:29: "they get cognitively tired of doing the same thing and explore different actions"), exact control:
    each action (go on, back up) has a tiredness; the current one rises unless it pays off, the other recovers; switch when the current is
    hyst more tired than the other. Pay-off habituates too: the food counts only when it looks brighter than lately (a baseline that jumps
    up to the eye sum and sinks slowly, HAB=1), so walking back into the same corner is no pay-off. Frustration (a slow sum of no pay-off,
    FR=1) widens hyst, so each failed round of tries lasts longer (longer back-ups). No scene knowledge."""
    def __init__(self):
        g = lambda k, d: float(os.environ.get(k, d))
        self.tau, self.trec, self.hyst, self.payv, self.k, self.see = g('TAU', '2'), g('TREC', '4'), g('HYST', '1'), g('PAYV', '0.1'), g('TK', '0'), g('TSEE', '0.05')
        self.hab, self.btau, self.fr, self.ftau, self.fmax = g('HAB', '1'), g('BTAU', '10'), g('FR', '1'), g('FTAU', '6'), g('FMAX', '4')
        self.bcost = g('BCOST', '0'); self.T = [0.0, 0.0]; self.cur = 0; self.b = None; self.db = 0.0; self.B = 0.0; self.F = 0.0
    def __call__(self, o):
        b = float(o['eye'].sum())
        if self.hab:                                                         # pay = brighter than the habituated baseline
            pay = float(np.clip((b - self.B) / self.payv, 0, 1)) if b > self.see else float(np.clip(abs(o['vf']) * VNORM / 0.5, 0, 1))
            self.B = b if b > self.B else self.B - (self.B - b) * C.DT / self.btau
        else:
            self.db += ((0.0 if self.b is None else (b - self.b) / C.DT) - self.db) * C.DT / 1.0; self.b = b
            pay = float(np.clip(self.db / self.payv, 0, 1)) if b > self.see else float(np.clip(abs(o['vf']) * VNORM / 0.5, 0, 1))
        if self.fr == 3:                                                     # goal frustration: rounds with no new best view of the food
            if b > getattr(self, 'best', 0.0) + float(os.environ.get('BMARG', '0.05')): self.best = b; self.won = True; self.F = max(0.0, self.F - float(os.environ.get('FSTEP', '1')))
            self.best = getattr(self, 'best', 0.0) - C.DT / self.btau * 0.1         # the best view fades slowly (food moves on)
        if self.cur == 1: pay = min(pay, 1 - self.bcost)                     # backing up never fully pays: it has a cost (BCOST)
        if self.fr == 1: self.F = float(np.clip(self.F + C.DT / self.ftau * (1 - 2 * pay), 0, self.fmax))
        if self.fr == 2:                                                     # frustration counts failed rounds: +FSTEP per switch with no pay-off since the last one
            self.paid = getattr(self, 'paid', 0.0) + pay * C.DT; self.F = max(0.0, self.F - pay * C.DT / self.ftau)
        c = self.cur; self.T[c] += C.DT / self.tau * (1 - pay); self.T[1 - c] = max(0.0, self.T[1 - c] - C.DT / self.trec)
        if self.T[c] > self.T[1 - c] + self.hyst * (1 + self.F):
            self.cur = 1 - c; self.db = 0.0
            if self.fr == 2:
                if self.paid < 0.2: self.F = min(self.fmax, self.F + float(os.environ.get('FSTEP', '0.5')))
                self.paid = 0.0
            if self.fr == 3 and self.cur == 1:                               # starting a new back-up: longer if the last round won nothing
                if not getattr(self, 'won', False): self.F = min(self.fmax, self.F + float(os.environ.get('FSTEP', '1')))
                self.won = False
        return (1.0, 1.0) if self.cur == 0 else (-1.0, self.k)


class TireShelf(Tire):
    """Tire with its three integrators (tiredness of go on, of back up, and frustration) as shelf two-way counters (decision thread,
    PR 92: library/twoway.py, decide/integrator.Counter, power-on probe read-out). Rates become one UP or DOWN tick per brain tick at most
    (pending count fires at +-0.5, as decide/integrator.Drives). Still hand-written: the pay-off with its habituated baseline, and the
    comparison that switches (a comparator cell is the decision thread's next step)."""
    def __init__(self, dens=None):
        super().__init__(); import importlib
        sys.path.insert(0, os.path.join(HERE, '..', 'decide')); IG = importlib.import_module('integrator')
        m = float(os.environ.get('DENS', '1')) if dens is None else dens; part = os.environ.get('TPART', 'twoway_s1'); self.NSC = IG.NS
        self.TS = float(os.environ.get('TSCALE', '3'))                       # tiredness at a full counter
        self.cT = [IG.Counter(1, m, 31, part), IG.Counter(1, m, 37, part)]; self.cF = IG.Counter(1, m, 41, part); self.q = [0.0, 0.0, 0.0]; self.IG = IG
    def _tick(self, c, i):
        up = self.q[i] >= 0.5; dn = self.q[i] <= -0.5; c.tick(np.array([up]), np.array([up or dn])); self.q[i] += -1.0 * up + 1.0 * dn
    def __call__(self, o):
        b = float(o['eye'].sum())
        pay = float(np.clip((b - self.B) / self.payv, 0, 1)) if b > self.see else float(np.clip(abs(o['vf']) * VNORM / 0.5, 0, 1))
        self.B = b if b > self.B else self.B - (self.B - b) * C.DT / self.btau
        n = self.NSC; c = self.cur
        if self.fr == 2: self.paid = getattr(self, 'paid', 0.0) + pay * C.DT; self.q[2] -= n / self.fmax * pay * C.DT / self.ftau
        else: self.q[2] += n / self.fmax * C.DT / self.ftau * (1 - 2 * pay)
        self.q[c] += n / self.TS * C.DT / self.tau * (1 - pay); self.q[1 - c] -= n / self.TS * C.DT / self.trec
        for i, ct in enumerate(self.cT): self._tick(ct, i)
        self._tick(self.cF, 2)
        T = [float(ct.level()[0]) * self.TS for ct in self.cT]; F = float(self.cF.level()[0]) * self.fmax; self.T, self.F = T, F
        if T[c] > T[1 - c] + self.hyst * (1 + F):
            self.cur = 1 - c
            if self.fr == 2:                                                 # a failed round: a burst of UP ticks (one per brain tick, as pending)
                if self.paid < 0.2: self.q[2] += n / self.fmax * float(os.environ.get('FSTEP', '0.5'))
                self.paid = 0.0
        return (1.0, 1.0) if self.cur == 0 else (-1.0, self.k)


class HabitPlace:
    """the shelf habituation part (PR 96: habit_links_s*, a ring whose input links tire of a repeated (kind, place) and recover in ~55 ticks)
    used as "I have failed here before": a failed attempt is a 3-tick pulse at the ring column of the bug's compass heading; the ring's
    response to it falls with each repeat at the same heading and is fresh at a new one. Ticked at HHZ per second (recovery ~ 55 / HHZ s)."""
    def __init__(self, name=None, N=None, m=None):
        N = int(os.environ.get('HN', '16')) if N is None else N
        sys.path.insert(0, os.path.join(HERE, '..', 'neurons')); import plastic as PL
        q = torch.load(os.path.join(HERE, 'parts', (name or os.environ.get('HPART', 'habit_links_s1')) + '.pt'))
        rule = PL.Rule(); rule.load_state_dict({k[5:]: v for k, v in q.items() if k.startswith('rule_')}); p = {k: v for k, v in q.items() if not k.startswith('rule_')}
        m = float(os.environ.get('DENS', '1')) if m is None else m
        self.ring = PL.PlasticRing(p, N, m, np.random.default_rng(5), 1, rule=rule); self.N = N; self.every = max(1, int(round(1 / (float(os.environ.get('HHZ', '5')) * C.DT)))); self.t = 0; self.q = []
        self.h0 = None
    def _bump(self, ang):
        ph = 2 * np.pi * np.arange(self.N) / self.N; d = np.remainder(ph - ang + np.pi, 2 * np.pi) - np.pi; return np.exp(-(d / (2 * np.pi / self.N)) ** 2 / (2 * 0.6 ** 2))
    @torch.no_grad()
    def fail(self, th):
        """a failed attempt at compass heading th: run the pulse now (3 ticks on + 3 read) -> response height relative to a fresh place"""
        b = torch.tensor(self._bump(th), dtype=torch.float32); x = torch.zeros(1, self.N, 2); x[0, :, 0] = b; col = int(np.argmax(b)); r = []
        for i in range(6): y = self.ring.step(x if i < 3 else torch.zeros(1, self.N, 2)); r.append(float(y[0, col]))
        h = max(r[1:5])
        if self.h0 is None: self.h0 = max(h, 1e-3)
        return float(np.clip(h / self.h0, 0, 1.5))
    @torch.no_grad()
    def tick(self):
        self.t += 1
        if self.t % self.every == 0: self.ring.step(torch.zeros(1, self.N, 2))


class TireHabit(Tire):
    """Tire whose back-ups grow longer where the bug has failed before: at each switch to backing up, the habit ring hears a failed attempt
    at the compass heading; its fading response h (1 fresh place, -> 0 after repeats) stretches the next back-up: hyst x (1 + HG (1 - h))"""
    def __init__(self):
        super().__init__(); self.hab_ring = HabitPlace(); self.hg = float(os.environ.get('HG', '3')); self.stretch = 1.0
    def __call__(self, o):
        self.hab_ring.tick(); c0 = self.cur; hy = self.hyst
        self.hyst = hy * (self.stretch if self.cur == 1 else 1.0); g, k = Tire.__call__(self, o); self.hyst = hy
        if c0 == 0 and self.cur == 1: h = self.hab_ring.fail(o['th']); self.stretch = 1 + self.hg * max(0.0, 1 - h); self.last_h = h
        return g, k


class DialGear:
    """committed reversing from shelf parts (coordinator pass 12-09 18:51): the gear is the head of the CHOICE DIAL (decide/dial.py, PR 98:
    a two-way ring of 12 slices holding a half-ring head; one tick turns it one slice, between ticks it holds). Go on at 0 deg, back up at
    180 deg; the gear is the side the head is on. The head only turns one way, like a clock hand, so a gear cycle is one turn:
      pushing without moving: the shelf EFFORT cell (effort_lp94, PRs 99/104: a field low-pass of the speed shortfall) turns it 0 -> 180;
      backing up: each DBACK/6 m travelled backwards turns it one slice, 180 -> 360, so a back-up is a committed DISTANCE;
      walking freely forward unwinds a half-pushed head (backward ticks, only before it reaches 90 deg).
    Optional place habituation (HABP=1): at each flip to back-up the shelf habit ring hears the compass heading; its fading answer h
    stretches DBACK by 1 + HG (1 - h). Hand-written: the spike makers (rate -> ticks) and the effort input's scaling, as in decide/."""
    def __init__(self):
        g = lambda k, d: float(os.environ.get(k, d)); sys.path.insert(0, os.path.join(HERE, '..', 'decide')); import importlib
        DL = importlib.import_module('dial'); EB = importlib.import_module('effort_body'); m = g('DENS', '1')
        self.d = DL.Dial(1, m, 3, start=0.0); self.ef = EB.Effort(1, os.environ.get('EKIND', 'part'), m, 1, np.random.default_rng(9))
        self.eth, self.pr, self.dback, self.k, self.ece = g('ETH', '0.3'), g('PR', '0.6'), g('DBACK', '2.5'), g('TK', '0'), g('ECE', '0.5')
        self.hg = g('HG', '3'); self.hab = HabitPlace() if os.environ.get('HABP', '0') == '1' else None; self.stretch = 1.0
        self.q = 0.0; self.gear = 1.0; self.n = self.d.n
    def head(self): return float(self.d.angle()[0]) % (2 * np.pi)
    def __call__(self, o):
        if self.hab is not None: self.hab.tick()
        v = o['vf'] * VNORM; a = self.head()
        u = float(np.clip(self.ece * (1 - max(0.0, self.gear * v) / 1.0), -0.5, 0.5)); E = float(self.ef.step(np.array([u]))[0])
        if self.gear > 0:
            if E > self.eth: self.q += self.pr * (E - self.eth)                              # pushing without moving: wind the hand on
            elif a < np.pi / 2 and v > 0.3: self.q -= v * C.DT / (self.dback / (self.n / 2))  # walking freely: unwind a half-pushed hand
        else: self.q += max(0.0, -v) * C.DT / (self.dback * self.stretch / (self.n / 2))      # backing: each DBACK/6 m backwards turns it a slice
        t = 1 if self.q >= 0.5 else (-1 if self.q <= -0.5 else 0); self.q = float(np.clip(self.q - t, -1, 1))
        if t: self.d.tick(np.array([t]))
        g0 = self.gear; self.gear = 1.0 if np.cos(self.head()) >= 0 else -1.0
        if g0 > 0 and self.gear < 0 and self.hab is not None: h = self.hab.fail(o['th']); self.stretch = 1 + self.hg * max(0.0, 1 - h)
        return (self.gear, 1.0) if self.gear > 0 else (-1.0, self.k)


def obs(bug, eye, fl, s):
    e = bug.e; return dict(th=float(e.th), s=float(s), eye=eye, fl=fl, touch=float(max(fl.max(), e.touch[:2].max())), vf=bug.vs / VNORM, om=bug.om, b0=float(e.b[0] / M.BMAX), gear=bug.gear)


@torch.no_grad()
def episode(kind, seed, ns, policy, bugname='A', tmax=TMAX, track=False):
    rng = np.random.default_rng(seed); wd, tgt = scene(kind, rng, ns); bug = Bug(bugname, ns, wd, seed); s = 0.0; rev = 0; path = []; T = int(tmax / C.DT)
    for t in range(T):
        h, eye, fl = bug.senses(tgt); g, k = policy(obs(bug, eye, fl, s)); rev += g < 0; s = bug.step(eye, g, k)
        if track and t % 5 == 0: path.append([*bug.e.to_world(bug.e.shape()[0]).round(3).tolist(), int(g < 0)])
        if np.hypot(*(tgt - bug.head())) < BG.EAT: break
    ok = np.hypot(*(tgt - bug.head())) < BG.EAT
    r = dict(kind=kind, seed=seed, eaten=bool(ok), time=(t + 1) * C.DT if ok else tmax, rev_share=rev / (t + 1), dist=float(np.hypot(*(tgt - bug.head()))))
    if track: r.update(path=path, posts=wd.posts.round(3).tolist(), tgt=tgt.tolist())
    return r


# ------------------------------------------------------------------ the gear cell (trained) and its port
LAY, OUTS = ['F', 'F', 'P', 'P', 'F', 'F'], [2, 3]   # fields: eyes, steer want, feelers, body; outputs: gear (slice 2), back-steer scale (slice 3)


def fields(o):
    """the four field arrows (x mirror-odd, y mirror-even): eyes (eL - eR, eL + eR), steer want (s, 0), feelers (fl - fr, max),
    body (turn rate / 2, smoothed forward speed / walking speed). A mirrored world negates every x."""
    e, f = o['eye'], o['fl']
    return np.array([[e[0] - e[1], e[0] + e[1]], [o['s'], 0.0], [f[0] - f[1], max(f[0], f[1])], [o['om'] / 2, o['vf']]], np.float32)


MIR = torch.tensor([-1.0, 1.0])
RULER = int(os.environ.get('RULER', '0')); RULER_PART, RULER_PIECES = os.environ.get('RULER_PART', 'relay_avg_s3'), 12


class Ruler:
    """how far have I walked, and which way: the shelf relay chain (12 pieces of 4 slices, relay_avg_s3) clocked by the bug's own
    speed sense (one tick per SEG/5 of travel, either way; the same distance clock as the bend board), its head fed the speed sense
    (0.8 x smoothed forward speed / walking speed). The front of a change of direction travels down the chain as the bug walks, so the
    chain's mean arrow ramps from +0.8 (walked forward for the last ~8 m) to -0.8 (backed ~8 m): an integrator made by shape
    (the biped's relay timer, PR 80, clocked by distance). Read as the mean arrow x over the part slices; no trained read-out."""
    def __init__(self):
        self.ch = CP.Chain([[RULER_PART, 4]] * RULER_PIECES, lambda n: lib.load(n)); self.odo = 0.0; self.r = 0.0

    @torch.no_grad()
    def step(self, vs):
        self.odo += abs(vs) * VNORM * C.DT; d = M.SEG / 5
        while self.odo >= d:
            self.odo -= d; x = self.ch.step(torch.tensor([[0.8 * float(np.clip(vs, -1, 1)), 0.0]]))[0]; self.r = float(x.mean())
        return self.r


def with_ruler(F):
    """recorded fields [T, 4, 2] -> the same with the ruler in the steer field's y (replayed from the recorded speed sense)"""
    R = Ruler(); F = F.clone()
    for t in range(len(F)): F[t, 1, 1] = R.r; R.step(float(F[t, 3, 1]))
    return F


def pair_run(st, F, noise=0.0, h=None):
    """st: strip of the cell; F [B, T, 4, 2]. Mirror pair with EVEN outputs: out = (g(f) + g(mirror f)) / 2. -> [B, T, 2], h"""
    B, T = F.shape[:2]; FF = torch.cat([F, F * MIR], 0); h = st.zeros(2 * B) if h is None else h; out = []
    for t in range(T):
        h, ar = st.step(h, FF[:, t], noise); out.append(ar[:, OUTS, 0])
    o = torch.stack(out, 1); return 0.5 * (o[:B] + o[B:]), h


class GearCell:
    """a shelf gear cell as a live policy: gear = sign of its first output, back-steer scale k = clip((x2 + 1) / 2, 0, 1)"""
    def __init__(self, name, dens=None):
        p = lib.load(name) if isinstance(name, str) else name; slots = [None if x == 'F' else p for x in LAY]; dens = float(os.environ.get('DENS', '1')) if dens is None else dens
        if dens != 1:
            import density as DN; DN.KEEP_HEAR = False; self.st = DN.DenseStrip(slots, dens, True, np.random.default_rng(int(100 * dens) + 7))
        else: self.st = PT.Strip(slots)
        self.h = None; self.last = (1.0, 1.0); self.ruler = Ruler() if (RULER or (isinstance(name, str) and lib.meta(name)['school']['env'].get('RULER'))) else None

    @torch.no_grad()
    def __call__(self, o):
        F = torch.tensor(fields(o))[None, None]
        if self.ruler is not None: F[0, 0, 1, 1] = self.ruler.r; self.ruler.step(o['vf'])
        y, self.h = pair_run(self.st, F, 0.0, self.h); g, k = float(y[0, 0, 0]), float(y[0, 0, 1])
        self.last = (g, k); return (1.0 if g >= 0 else -1.0), float(np.clip((k + 1) / 2, 0, 1))


@torch.no_grad()
def wood_day(world_seed, ns, policy, bugname='A'):
    """the antenna arena's wood piles (library/antscan.py wood_world: fallen trees with side branches, branches with stubs) in bug.py's
    food arena (20 m disc, 10 food, 60 s); the bug starts at the centre at a random heading. stuck = share of 5 s windows with < 0.3 m of head travel"""
    rng = np.random.default_rng(world_seed); wd = AS.wood_world(rng); bug = Bug(bugname, ns, wd, world_seed); th0 = rng.uniform(0, 2 * np.pi)
    c, _ = bug.e.shape(); bug.e.th = th0; bug.e.pos = -np.array([np.cos(th0), np.sin(th0)]) * M.SEG / 2
    def place(n):
        f = BG.new_food(rng, n)
        for i in range(n):
            while not wd.ground(f[i:i + 1])[0] or min(np.hypot(*(wd.posts[:, :2] - f[i]).T)) < 0.8: f[i] = BG.new_food(rng, 1)[0]
        return f
    food = place(BG.NFOOD); eaten = 0; s = 0.0; heads = []; rev = 0
    for t in range(int(BG.SECS / C.DT)):
        h = bug.head(); eye = SK.eyes(h, bug.e.th, food); fl = AS.feel(h, bug.e.th, wd.posts, np.array([AS.BASE_ANG, -AS.BASE_ANG]))
        g, k = policy(obs(bug, eye, fl, s)); rev += g < 0; s = bug.step(eye, g, k); heads.append(h)
        d = np.hypot(*(food - bug.head()).T); hit = d < BG.EAT
        if hit.any(): eaten += int(hit.sum()); food[hit] = place(int(hit.sum()))
    H_ = np.array(heads); w = int(5 / C.DT); moves = [np.hypot(*(H_[i + w] - H_[i])) for i in range(0, len(H_) - w, w)]
    return dict(eaten=eaten, stuck=float(np.mean(np.array(moves) < 0.3)), rev_share=rev / len(heads))


def wood_cmd():
    arm = os.environ.get('ARM', 'fwd'); ns = int(os.environ.get('NS', '12')); N = int(os.environ.get('N', '8')); W0 = int(os.environ.get('W0', '310000')); res = []; t0 = time.time()
    for b in os.environ.get('BUGS', 'A,B,C').split(','):
        for w in range(N):
            r = wood_day(W0 + w, ns, policy_of(arm), b); r.update(bug=b, world=w); res.append(r)
        rr = [r for r in res if r['bug'] == b]
        print(f'wood {arm} ns{ns} bug {b}: food {np.mean([r["eaten"] for r in rr]):.2f} stuck {np.mean([r["stuck"] for r in rr]):.3f} reversing {np.mean([r["rev_share"] for r in rr]):.2f} ({N} worlds) {time.time() - t0:.0f}s', flush=True)
    fn = f'{OUT}/wood_{arm.replace(":", "_")}_ns{ns}{os.environ.get("TAG", "")}.json'; json.dump(res, open(fn, 'w'), indent=1)
    print(f'wood {arm} ns{ns}: food {np.mean([r["eaten"] for r in res]):.2f} stuck {np.mean([r["stuck"] for r in res]):.3f} -> {fn}', flush=True)


def policy_of(arm):
    if arm == 'fwd': return Fwd()
    if arm == 'hand': return Hand()
    if arm == 'tire': return Tire()
    if arm == 'tireshelf': return TireShelf()
    if arm == 'tirehabit': return TireHabit()
    if arm == 'dial': return DialGear()
    if arm.startswith('cell:'): return GearCell(arm[5:])
    raise ValueError(arm)


def scenes_cmd():
    arm = os.environ.get('ARM', 'fwd'); ns = int(os.environ.get('NS', '12')); N = int(os.environ.get('N', '24')); S0 = int(os.environ.get('S0', '900000'))
    bugs = os.environ.get('BUGS', 'A').split(','); kinds = os.environ.get('KINDS', 'tight,wall,pocket,wedge').split(','); res = []; t0 = time.time()
    for k in kinds:
        for b in bugs:
            for i in range(N):
                r = episode(k, S0 + i, ns, policy_of(arm), b); r['bug'] = b; res.append(r)
            rr = [r for r in res if r['kind'] == k and r['bug'] == b]
            print(f'{arm} ns{ns} bug {b} {k}: eaten {np.mean([r["eaten"] for r in rr]):.2f} time {np.mean([r["time"] for r in rr]):.1f} s reversing {np.mean([r["rev_share"] for r in rr]):.2f} ({N}) {time.time() - t0:.0f}s', flush=True)
    fn = f'{OUT}/scenes_{arm.replace(":", "_")}_ns{ns}{os.environ.get("TAG", "")}.json'; json.dump(res, open(fn, 'w'), indent=1); print('wrote', fn)


# ------------------------------------------------------------------ the early latch screen
SCREEN_S0 = int(os.environ.get('SCREEN_S0', '700000'))                    # training-side scenes, never the fresh set (S0 950000)


@torch.no_grad()
def screen(policy_fn, n=3):
    """a small closed-loop test of a gear policy (made fresh per episode by policy_fn) on n starts of each scene, bug A ->
    the largest reverse share over the scenes (a latching cell backs up all the time once it starts), eaten per scene, latch flag"""
    out = {}
    for k in ('tight', 'wall', 'pocket', 'wedge'):
        rr = [episode(k, SCREEN_S0 + i, 12, policy_fn(), 'A') for i in range(n)]
        out[k] = dict(eaten=sum(r['eaten'] for r in rr), rev=round(float(np.mean([r['rev_share'] for r in rr])), 3), time=round(float(np.mean([r['time'] for r in rr])), 2))
    out['rev_max'] = max(out[k]['rev'] for k in ('tight', 'wall', 'pocket', 'wedge')); out['latch'] = out['rev_max'] > 0.8   # a latched cell backs up ~all the time somewhere
    out['score'] = out['pocket']['eaten'] + out['wedge']['eaten'] + (out['tight']['eaten'] + out['wall']['eaten']) / 2
    out['cost'] = round(float(np.mean([out[k]['time'] for k in ('tight', 'wall', 'pocket', 'wedge')])), 2); return out   # mean time to food (30 s if not), the pick key


def screen_cmd():
    """CELLS=a,b,... [BEND] -> screen each cell -> results/reverse/screen_<TAG>.json"""
    res = {}
    for c in os.environ.get('CELLS', 'gear_avg_s1_r').split(','):
        t0 = time.time(); res[c] = screen((lambda c=c: Fwd()) if c == 'fwd' else (lambda c=c: Tire()) if c == 'tire' else (lambda c=c: TireShelf()) if c == 'tireshelf' else (lambda c=c: TireHabit()) if c == 'tirehabit' else (lambda c=c: DialGear()) if c == 'dial' else (lambda c=c: GearCell(c)), int(os.environ.get('N', '3')))
        print(c, json.dumps(res[c]), f'{time.time() - t0:.0f}s', flush=True)
    fn = f'{OUT}/screen_{BEND}{os.environ.get("TAG", "")}.json'; json.dump(res, open(fn, 'w'), indent=1); print('wrote', fn)


# ------------------------------------------------------------------ the trial school: the body tries, the outcome labels
OPTS = [(1.0, 1.0, 0.0)] + [(-1.0, k, d) for k in (0.0, 1.0) for d in (2.0, 4.0, 6.0)]   # (gear, back-steer scale, seconds): go on; back 2, 4 or 6 s, straight or steering
LOSS, SHARP, LONG = os.environ.get('LOSS', 'mse'), float(os.environ.get('SHARP', '6')), int(os.environ.get('LONG', '0'))
H, EVERY, MARGIN = float(os.environ.get('H', '14')), int(os.environ.get('EVERY', '50')), float(os.environ.get('MARGIN', '1.0'))


class Explore:
    """the driver while recording (round 0): forward, with back-up bouts of random length (0.5-4 s) and steer scale (0 or 1) started at
    random (about one per 3 s). It knows nothing of walls; it only makes sure both gears are visited in every kind of state."""
    def __init__(self, rng): self.rng = rng; self.left = 0; self.k = 0.0
    def __call__(self, o):
        if self.left > 0: self.left -= 1; return -1.0, self.k
        if self.rng.random() < C.DT / 3.0: self.left = int(self.rng.uniform(0.5, 4.0) / C.DT); self.k = float(self.rng.integers(2)); return -1.0, self.k
        return 1.0, 1.0


@torch.no_grad()
def trial(bug, tgt, opt, cont):
    """one try from a copy of the bug: option opt = (gear, k, seconds) held, then the continuation policy (forward, or a gear cell) -> cost (s):
    time to reach the target, or H + the distance left / walking speed"""
    b = copy.deepcopy(bug); c = copy.deepcopy(cont); s = b.s0 if hasattr(b, 's0') else 0.0; n = int(H / C.DT); nd = int(opt[2] / C.DT)
    for t in range(n):
        h, eye, fl = b.senses(tgt)
        if near(tgt, h) < BG.EAT: return t * C.DT
        g, k = opt[:2] if t < nd else c(obs(b, eye, fl, s))
        s = b.step(eye, g, k)
    return H + near(tgt, b.head()) / VNORM


def near(tgt, h): T = tgt if tgt.ndim == 2 else tgt[None]; return float(np.hypot(*(T - h).T).min())


@torch.no_grad()
def record_episode(kind, seed, ns, bugname, driver, cont_name=None, tmax=20.0):
    """drive with `driver`; every EVERY ticks, try all OPTS from a copy (continuation: forward, or a gear cell) -> fields [T, 4, 2], labels"""
    rng = np.random.default_rng(seed); wd, tgt = scene(kind, rng, ns); bug = Bug(bugname, ns, wd, seed); s = 0.0; Fs, lab = [], []
    for t in range(int(tmax / C.DT)):
        h, eye, fl = bug.senses(tgt)
        if np.hypot(*(tgt - h)) < BG.EAT: break
        o = obs(bug, eye, fl, s); Fs.append(fields(o))
        if t % EVERY == 0 and t > 0:
            cont = GearCell(cont_name) if cont_name else Fwd()
            lab.append([t] + [trial(bug, tgt, op, cont) for op in OPTS])
        g, k = driver(o); s = bug.step(eye, g, k)
    return np.array(Fs, np.float32), np.array(lab, np.float32)


@torch.no_grad()
def record_wood(seed, ns, bugname, driver, cont_name=None, tmax=30.0):
    """a wood_day (many food items, wood piles) driven by `driver`, labelled as record_episode; trial cost = time to the first item eaten"""
    rng = np.random.default_rng(seed); wd = AS.wood_world(rng); bug = Bug(bugname, ns, wd, seed); th0 = rng.uniform(0, 2 * np.pi)
    bug.e.th = th0; bug.e.pos = -np.array([np.cos(th0), np.sin(th0)]) * M.SEG / 2
    def place(n):
        f = BG.new_food(rng, n)
        for i in range(n):
            while not wd.ground(f[i:i + 1])[0] or min(np.hypot(*(wd.posts[:, :2] - f[i]).T)) < 0.8: f[i] = BG.new_food(rng, 1)[0]
        return f
    food = place(BG.NFOOD); s = 0.0; Fs, lab = [], []
    for t in range(int(tmax / C.DT)):
        h, eye, fl = bug.senses(food); o = obs(bug, eye, fl, s); Fs.append(fields(o))
        if t % EVERY == 0 and t > 0:
            cont = GearCell(cont_name) if cont_name else Fwd(); lab.append([t] + [trial(bug, food.copy(), op, cont) for op in OPTS])
        g, k = driver(o); s = bug.step(eye, g, k)
        hit = np.hypot(*(food - bug.head()).T) < BG.EAT
        if hit.any(): food[hit] = place(int(hit.sum()))
    return np.array(Fs, np.float32), np.array(lab, np.float32)


def record_cmd():
    """SHARD=i NSHARD=n ROUND=r [CONT=<cell>] [DRIVE=<cell>]: episodes of every scene kind, recorded and labelled -> rec_r<r>_<i>.pt"""
    sh, nsh, rnd = int(os.environ.get('SHARD', '0')), int(os.environ.get('NSHARD', '1')), int(os.environ.get('ROUND', '0'))
    N = int(os.environ.get('N', '12')); kinds = os.environ.get('KINDS', 'tight,wall,pocket,wedge').split(','); ns_list = [int(x) for x in os.environ.get('NSS', '12').split(',')]
    cont, drv = os.environ.get('CONT') or None, os.environ.get('DRIVE') or None; eps = []; t0 = time.time(); j = 0
    for k in kinds:
        for ns in ns_list:
            for i in range(N):
                j += 1
                if j % nsh != sh: continue
                seed = 500000 + 1000 * rnd + 37 * i + 7 * ns + kinds.index(k); rng = np.random.default_rng(seed + 1)
                driver = GearCell(drv) if drv and rng.random() < 0.7 else Explore(rng)
                F, L = record_wood(seed, ns, 'ABC'[i % 3], driver, cont) if k == 'wood' else record_episode(k, seed, ns, 'ABC'[i % 3], driver, cont)
                eps.append(dict(kind=k, ns=ns, seed=seed, bend=BEND, F=torch.tensor(F), L=torch.tensor(L)))
                print(f'record r{rnd} shard {sh} {k} ns{ns} ep {i}: {len(F)} ticks, {len(L)} labels, back better at {np.mean((L[:, 2:].min(1) < L[:, 1] - MARGIN)) if len(L) else 0:.2f}  {time.time() - t0:.0f}s', flush=True)
    torch.save(eps, f'{OUT}/rec_r{rnd}_{sh}.pt')


def targets(L):
    """labels [n, 1 + len(OPTS)] (tick, costs) -> gear target (+1 go on / -1 back), its weight, k target (+1 steer / -1 straight), its weight"""
    c = L[:, 1:]; fwd = c[:, 0]; bk = c[:, 1:]; best = bk.min(1).values; back = best < fwd - MARGIN; gap = (fwd - best).abs()
    g = torch.where(back, -1.0, 1.0); wg = torch.where(gap > MARGIN, 1.0, 0.3)
    ib = bk.argmin(1); kk = torch.tensor([OPTS[1 + i][1] for i in ib.tolist()]) * 2 - 1; wk = back.float(); return g, wg, kk, wk


def windows(eps, W):
    X, G, WG, KK, WK, ID = [], [], [], [], [], []
    for j, e in enumerate(eps):
        if not len(e['L']): continue
        g, wg, kk, wk = targets(e['L']); F = e['F']
        for i, t in enumerate(e['L'][:, 0].long().tolist()):
            if t >= len(F): continue
            a = max(0, t - W + 1); x = F[a:t + 1]
            if len(x) < W: x = torch.cat([x[:1].expand(W - len(x), -1, -1), x], 0)       # front padded with the first frame
            X.append(x); G.append(g[i]); WG.append(wg[i]); KK.append(kk[i]); WK.append(wk[i]); ID.append(j)
    return torch.stack(X), torch.stack(G), torch.stack(WG), torch.stack(KK), torch.stack(WK), torch.tensor(ID)


def long_windows(eps, W):
    """every episode cut into windows of W ticks (stride W/2, padded at the front with the first frame); per tick a gear target and
    weight (0 where no label), so the loss sees every label in the window and the cell runs through its own long back-ups"""
    X, G, WG, KK, WK, EP = [], [], [], [], [], []
    for j, e in enumerate(eps):
        if not len(e['L']): continue
        g, wg, kk, wk = targets(e['L']); F = e['F']; T = len(F); gg = torch.zeros(T); ww = torch.zeros(T); k2 = torch.zeros(T); w2 = torch.zeros(T)
        for i, t in enumerate(e['L'][:, 0].long().tolist()):
            if t < T: gg[t], ww[t], k2[t], w2[t] = g[i], wg[i], kk[i], wk[i]
        pad = max(W // 2, W - T); F = torch.cat([F[:1].expand(pad, -1, -1), F]); z = torch.zeros(pad)
        gg, ww, k2, w2 = [torch.cat([z, v]) for v in (gg, ww, k2, w2)]
        for a in range(0, max(1, len(F) - W + 1), W // 2):
            if ww[a + 25:a + W].sum() == 0: continue
            X.append(F[a:a + W]); G.append(gg[a:a + W]); WG.append(ww[a:a + W]); KK.append(k2[a:a + W]); WK.append(w2[a:a + W]); EP.append(j)
    return torch.stack(X), torch.stack(G), torch.stack(WG), torch.stack(KK), torch.stack(WK), torch.tensor(EP)


def load_recs(rounds):
    eps = []
    for f in sorted(os.listdir(OUT)):
        if f.startswith('rec_r') and f.endswith('.pt') and int(f[5:].split('_')[0]) in rounds: eps += torch.load(f'{OUT}/{f}')
    rb = os.environ.get('RBEND', 'all')                                  # labels from one bend board only (episodes before 12-09 13:47 are joint)
    if rb != 'all': eps = [e for e in eps if e.get('bend', 'joint') == rb]
    if RULER:
        for e in eps: e['F'] = with_ruler(e['F'])
    return eps


def school_cmd():
    """SEED=s RECS=0[,1] STEPS=2000 CURR=1000: the gear cell on the trial labels -> library/parts/gear_avg_s<seed>[TAG]"""
    import school as SC, density as DN
    DN.KEEP_HEAR = False; seed = int(os.environ.get('SEED', '1')); steps = int(os.environ.get('STEPS', '2000')); curr = int(os.environ.get('CURR', '1000'))
    rounds = [int(x) for x in os.environ.get('RECS', '0').split(',')]; W = int(os.environ.get('WIN', '100')); tag = os.environ.get('TAG', '')
    torch.manual_seed(seed); rng = np.random.default_rng(seed + 77); eps = load_recs(rounds)
    X, G, WG, KK, WK, ID = windows(eps, W); held = np.random.default_rng(0).permutation(len(eps))[:max(4, len(eps) // 6)]; te = torch.tensor(np.isin(ID.numpy(), held))
    if LONG:
        XL, GL, WGL, KKL, WKL, EPL = long_windows(eps, LONG); trl = np.where(~np.isin(EPL.numpy(), held))[0]
    tr = np.where(~te.numpy())[0]; print(f'gear school s{seed}: {len(eps)} episodes, {len(tr)} train labels ({(G[tr] < 0).float().mean():.2f} back), {int(te.sum())} held out, {steps} steps', flush=True)
    CKPT = [int(x) for x in os.environ.get('CKPT', '').split(',') if x]; screens = {}; snaps = {}
    net = SC.Part(seed); init = os.environ.get('INIT')
    if init:                                                                 # fine-tune a shelf gear cell (owner 12-09: small step, saved as its own entry)
        q = lib.load(init); lg = lambda v: torch.log(v / (1 - v))
        with torch.no_grad():
            net.r_raw.copy_(lg(q['r'])); net.th.copy_(q['th']); net.z_raw.copy_(lg(q['z'])); net.B.copy_(q['B']); net.G.copy_(q['G']); net.A.copy_(q['A']); net.base.copy_(q['base'])
    opt = torch.optim.Adam(net.parameters(), lr=float(os.environ.get('LR', '0.01'))); hist = []; t0 = time.time(); MS = [float(x) for x in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
    for step in range(1, steps + 1):
        i = torch.tensor(rng.choice(trl if LONG else tr, 24 if LONG else 48)); m = 1.0 if step <= curr else float(rng.choice(MS))
        st = DN.DenseStrip([None if x == 'F' else net.part() for x in LAY], m, True, rng)
        if LONG:
            y, _ = pair_run(st, XL[i], PT.NOISE); w0 = WGL[i].clone(); w0[:, :25] = 0; wk0 = WKL[i].clone(); wk0[:, :25] = 0; sp = torch.nn.functional.softplus
            loss = (w0 * sp(-SHARP * GL[i] * y[..., 0])).sum() / w0.sum().clamp(min=1) + 0.5 * (wk0 * sp(-SHARP * KKL[i] * y[..., 1])).sum() / wk0.sum().clamp(min=1)
        elif LOSS == 'logit':                                                # a loss on the sign only (the board reads the sign)
            y, _ = pair_run(st, X[i], PT.NOISE); y = y[:, -1]
            loss = (WG[i] * torch.nn.functional.softplus(-SHARP * G[i] * y[:, 0])).sum() / WG[i].sum() + 0.5 * (WK[i] * torch.nn.functional.softplus(-SHARP * KK[i] * y[:, 1])).sum() / WK[i].sum().clamp(min=1)
        else:
            y, _ = pair_run(st, X[i], PT.NOISE); y = y[:, -1]
            loss = (WG[i] * (y[:, 0] - G[i]) ** 2).sum() / WG[i].sum() + 0.5 * (WK[i] * (y[:, 1] - KK[i]) ** 2).sum() / WK[i].sum().clamp(min=1)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, loss=round(loss.item(), 4))); print(f'gear s{seed} step {step} m {m:g} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        if step in CKPT:                                                     # the early latch screen on a snapshot, in the body
            pc = net.part(True); snaps[step] = pc; screens[step] = screen(lambda: GearCell(pc)); print(f'gear s{seed} screen at {step}: {json.dumps(screens[step])}', flush=True)
    p = net.part(True); picked = steps
    if CKPT:                                                                 # keep the best snapshot by the body screen (training-side scenes), latched ones never
        screens[steps] = screen(lambda: GearCell(p)); snaps[steps] = p; print(f'gear s{seed} screen at {steps}: {json.dumps(screens[steps])}', flush=True)
        if os.environ.get('PICK', '1') == '1':
            ok = [st for st in screens if not screens[st]['latch']]
            if ok: picked = min(ok, key=lambda st: (screens[st]['cost'], -st)); p = snaps[picked]
        print(f'gear s{seed} picked snapshot {picked}', flush=True)
    sc = gear_test(p, X[te], G[te], WG[te], KK[te], WK[te]); name = f'gear_avg_s{seed}{tag}'
    meta = dict(kind='cell', job='gear', seed=seed, port=dict(slots=LAY, out_slices=OUTS, fields=['eyes (eL-eR, eL+eR)', 'steer want (s, ruler: mean arrow of the distance-clocked relay chain)' if RULER else 'steer want (s, 0)', 'feelers (fl-fr, max)', 'body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)'],
                outputs=['gear (sign: >= 0 forward, < 0 backward)', 'back-steer scale k = clip((x+1)/2, 0, 1)'], pair='mirror pair, even outputs: (g(f) + g(mirror f)) / 2'),
                school=dict(script='library/reverse.py school', env=dict(SEED=seed, STEPS=steps, CURR=curr, RECS=rounds, WIN=W, LOSS=LOSS, SHARP=SHARP, LONG=LONG, RULER=RULER, LR=os.environ.get('LR', '0.01'), INIT=os.environ.get('INIT')), labels=len(tr), avg=True, ms=MS,
                            teacher='none: trial labels (copies of the bug try go-on vs back 2/4/6 s straight/steering; outcome = time to the target)'),
                scores=sc, ready=sc['m1']['acc'] >= 0.8, bar='gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x', hist=hist, screens=screens, picked=picked, bend=os.environ.get('RBEND', 'all'), board=BEND)
    lib.save(name, p, meta); print(name, json.dumps(sc), flush=True)


@torch.no_grad()
def gear_test(p, X, G, WG, KK, WK):
    import density as DN
    out = {}
    for m in (0.5, 1.0, 2.0, 3.0):
        st = DN.DenseStrip([None if x == 'F' else p for x in LAY], m, True, np.random.default_rng(int(10 * m))) if m != 1 else PT.Strip([None if x == 'F' else p for x in LAY])
        y, _ = pair_run(st, X); y = y[:, -1]; dec = WG > 0.5
        out[f'm{m:g}'] = dict(acc=round(float(((y[:, 0] >= 0) == (G >= 0))[dec].float().mean()), 3), back_recall=round(float((y[:, 0] < 0)[dec & (G < 0)].float().mean()), 3),
                              k_acc=round(float(((y[:, 1] >= 0) == (KK >= 0))[WK > 0].float().mean()), 3) if (WK > 0).any() else None)
    return out


def export_cmd():
    """recorded Python episodes for the site page docs/reverse/ (no simulation in the browser): 4 scenes x 2 starts, forward only and
    the gear cell, centres every 5 ticks (0.1 s) and the gear -> docs/reverse/days.json"""
    out = dict(scenes=[]); cell = os.environ.get('CELL', 'gear_avg_s1_r')
    for kind in ('pocket', 'wedge', 'wall', 'tight'):
        for sd in (950001, 950004):
            sc = dict(kind=kind, seed=sd, runs={})
            for arm in ('fwd', 'cell:' + cell):
                r = episode(kind, sd, 12, policy_of(arm), 'A', track=True)
                sc['posts'] = [[round(x, 2) for x in q] for q in r['posts']]; sc['tgt'] = [round(x, 2) for x in r['tgt']]
                sc['runs']['fwd' if arm == 'fwd' else 'gear'] = dict(eaten=r['eaten'], time=round(r['time'], 2), rev=round(r['rev_share'], 3),
                                                                    path=[[round(c, 2) for xy in q[:-1] for c in xy] + [q[-1]] for q in r["path"]])
            out['scenes'].append(sc); print(kind, sd, {k: (v['eaten'], v['time']) for k, v in sc['runs'].items()}, flush=True)
    fn = os.path.join(HERE, '..', 'docs', 'reverse', 'days.json'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    json.dump(out, open(fn, 'w'), separators=(',', ':')); print('wrote', fn, os.path.getsize(fn))


@torch.no_grad()
def ref_cmd():
    """a gear cell's inputs and outputs tick by tick in a pocket and a wedge (for walk/web/gear_test.js): fields before the ruler, speed sense, outputs"""
    out = {}
    for name in ('gear_avg_s1_r', 'gear_avg_s7_r'):
        rows = []; pol = GearCell(name)
        class Rec:
            def __call__(self, o): g, k = pol(o); rows.append(dict(f=fields(o).tolist(), vf=o['vf'], y=list(pol.last), r=pol.ruler.r)); return g, k
        for kind, sd in (('pocket', 950001), ('wedge', 950002)): episode(kind, sd, 12, Rec(), 'A', tmax=12)
        out[name] = rows
    fn = os.path.join(HERE, 'results', 'js_ref_gear.json'); json.dump(out, open(fn, 'w')); print('wrote', fn, {k: len(v) for k, v in out.items()})


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'scenes'
    dict(scenes=scenes_cmd, record=record_cmd, school=school_cmd, wood=wood_cmd, ref=ref_cmd, export=export_cmd, screen=screen_cmd)[cmd]()
