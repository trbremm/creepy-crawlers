"""Creature rigs for the energy kit (library/energy.py): the fruit fly, the biped and the seeing bug, each stepped one brain tick at a time,
with named ports (the arrows crossing joins), the volumes inside (VolView), a nudge(port, delta) for twin runs, and a state difference.
The rigs replay exactly the creatures' own loops (fly/fly.py world, biped/run.py episode, vision/seebug.py day); nothing is retrained.

Join scales (the sleep balance, energy/balance.py): every arrow adder can run behind a per-component input scale S, out = part(S a, S b) / S.
For an exact adder that is the same law at any S; for a trained part it moves the traffic to where the part is most precise.
The biped already has this (biped/brain.py Walk.S, IN = 0.25 and PIN = 2 for the placement sum); the fly gets it here (Scaled)."""
import os, sys, math, copy
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in ('library', 'walk', 'vision', 'bug', 'fly'):          # biped/ is added by BipedRig only (its board.py shadows ribbon/board.py: one creature per process)
    q = os.path.join(ROOT, p)
    if q not in sys.path: sys.path.insert(0, q)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import energy as EN


def strip_view(name, st, get_h, out_slice=1):
    return EN.VolView(name, st.W, st.A, st.isf, get_h, fw=st.fw, rd=st.rd, sl=st.sl, out_slice=out_slice)


class _H:
    """a getter for a state held in a list/attribute (no lambdas: rigs are deep-copied for twin runs)"""
    def __init__(self, obj, attr, idx=None, sl=None): self.obj, self.attr, self.idx, self.sl = obj, attr, idx, sl
    def __call__(self):
        h = getattr(self.obj, self.attr)
        if self.idx is not None: h = h[self.idx]
        if self.sl is not None: h = h[:, self.sl[0]:self.sl[1]]
        return h


# ==================================================================== fruit fly
class Scaled:
    """an adder bank behind per-adder, per-component input scales S [n, 2]: out = inner(S a, S b) / S (same law for an exact adder).
    Also keeps the last inputs and outputs (for the join SNR)."""
    def __init__(self, inner, S=None):
        self.inner = inner; n = len(inner.out); self.S = np.ones((n, 2)) if S is None else np.asarray(S, float); self.a = np.zeros((n, 2)); self.b = np.zeros((n, 2))
        self.out = np.zeros((n, 2)); self.pend = np.zeros((n, 2))
    def step(self, a, b):
        self.a, self.b = np.asarray(a, float).copy(), np.asarray(b, float).copy()
        self.out = self.inner.step(self.S * a, self.S * b) / self.S + self.pend; self.pend = np.zeros_like(self.pend); return self.out


class FlyRig:
    PORTS = ('eh', 'ev', 'lean', 'level', 'steady', 'climb', 'turn')

    def __init__(self, seed, m=1.0, world_seed=500, S=None, adder='part', secs=20.0):
        os.environ.setdefault('NORM', '1'); os.environ.setdefault('NORM_PART', 'norm_e05_avg_s{seed}')     # the toy's flight (log 2026-12-09 10:10)
        import fly as FY, flight as FL
        self.FY, self.FL = FY, FL
        self.brain = FY.make(adder, seed, m, 'part', world_seed - 500 if world_seed >= 500 else world_seed)
        self.brain.A = Scaled(self.brain.A, S)
        rng = np.random.default_rng(world_seed); self.rng = rng
        self.fly = FL.Fly((rng.uniform(0.1, 0.4), rng.uniform(0.1, 0.4), 0.15), world_seed)
        self.fly.Rm = FL.rot(np.array([0, 0, rng.uniform(-np.pi, np.pi)])); self.fruit = FY.new_fruit(rng)
        self.eaten = self.crashes = self.pause = 0; self.k = 0; self.secs = secs

    def step(self):
        FY, FL, fly = self.FY, self.FL, self.fly
        u = self.brain(fly, self.fruit) if self.pause <= 0 else dict(phiL=FL.PHI_HOVER, phiR=FL.PHI_HOVER, phi0=0.0, yaw=0.0)
        for _ in range(FY.SUB):
            fly.step(u, FY.GUST); self.k += 1; self.pause -= 1
            if np.linalg.norm(fly.p - self.fruit) < FY.EAT: self.eaten += 1; self.fruit = FY.new_fruit(self.rng)
            tilt = math.acos(np.clip(fly.Rm[2, 2], -1, 1))
            if fly.p[2] <= 0 or tilt > np.deg2rad(80) or np.any(fly.p < -0.02) or np.any(fly.p > FY.ROOM + 0.02):
                self.crashes += 1; fly.p = np.clip(fly.p, 0.05, FY.ROOM - 0.05); fly.p[2] = max(fly.p[2], 0.1); fly.v[:] = 0; fly.w[:] = 0
                fly.Rm = FL.rot(np.array([0, 0, FY.heading(fly.Rm)[1]])); self.pause = int(0.5 / FY.DT)

    def done(self): return self.fly.t >= self.secs

    def truth(self):
        """the true fruit direction in the heading frame (unit arrows: horizontal (ahead, left), vertical (ahead, up))"""
        Hh, _ = self.FY.heading(self.fly.Rm); d = Hh @ (self.fruit - self.fly.p); n = np.linalg.norm(d) + 1e-9
        return dict(bear_h=np.array([d[0], d[1]]) / (np.hypot(d[0], d[1]) + 1e-9), bear_v=np.array([math.hypot(d[0], d[1]), d[2]]) / n)

    def ports(self):
        b = self.brain; o = b.o
        return dict(eh=b.eh.copy(), ev=b.ev.copy(), lean=o[0].copy(), level=o[1].copy(), steady=o[2].copy(), climb=o[3].copy(), turn=o[4].copy())

    def adder_io(self): A = self.brain.A; return A.a.copy(), A.b.copy(), A.out.copy()

    def nudge(self, port, d):
        b = self.brain
        if port in ('eh', 'ev'): setattr(b, port, getattr(b, port) + d)
        else: b.A.pend[self.PORTS.index(port) - 2] += d          # the adder's next arrow carries an extra d (into the board and the hinge)

    def state_diff(self, other):
        """how differently the two bodies move: velocity (m/s x 10), attitude (up axis) and body rates (rad/s x 0.01); position is left out
        (a nudge moves the fly to another place for good, which is not a failure to forget)"""
        f, g = self.fly, other.fly; return float(np.linalg.norm(np.concatenate([10 * (f.v - g.v), f.Rm[:, 2] - g.Rm[:, 2], 0.01 * (f.w - g.w)])))

    def vols(self):
        b = self.brain; V = []
        for nm, e in (('eyeH', b.eH), ('eyeV', b.eV)):
            eye = e.e if hasattr(e, 'e') else e
            V.append(EN.VolView(nm, eye.S.W, eye.S.A, None, _H(eye, 'h')))
            if hasattr(e, 'c'): V.append(strip_view(nm + '_norm', e.c.st, _H(e.c, 'h')))
        inner = b.A.inner
        for i, nm in enumerate(self.PORTS[2:]): V.append(strip_view(nm, inner.st[i], _H(inner, 'h', i)))
        return V


# ==================================================================== biped
class BipedRig:
    PORTS = ('place', 'swing', 'knee', 'stance', 'mark')

    def __init__(self, seed, m=1.0, world_seed=900, S=None, gains='gains_walk_s3_r2', speed=0.4, target=None, push=None, secs=10.0):
        os.environ.setdefault('SWITCH', 'clock'); os.environ.setdefault('CLOCK', 'delay'); os.environ['M'] = str(m)   # the toy's walker (log 2026-12-09 10:59)
        sys.path.insert(0, os.path.join(ROOT, 'biped'))
        import json, world as W, board as BD, brain as BR
        self.W = W; g = json.load(open(os.path.join(ROOT, 'biped', 'results', gains + '.json')))['gains']
        self.w = W.World(world_seed)
        if push: self.w.set_push(*push)
        self.A = BD.make_adders('part', BR.Walk.n, seed, m, np.random.default_rng(10_000 + world_seed))
        self.b = BR.Walk(self.A, g)
        if S is not None: self.b.S = np.asarray(S, float).copy()
        self.speed, self.target, self.secs = speed, target, secs; self.fell = False; self.x0 = self.w.senses()['comx']; self.s = self.w.senses(); self.vs = []
        self.ai = np.zeros((5, 2)); self.bi = np.zeros((5, 2))
        self._wrap()

    def _wrap(self):
        """record the adder inputs (in port units) the brain hands to its bank"""
        self.A.__class__ = _rec_class()

    def step(self):
        if self.fell: return
        s = self.w.senses(); self.s = s
        if self.target is not None: self.b.target = self.target
        elif self.speed is not None: self.b.speed = self.speed
        u = self.b(s); ok = self.w.step(u); self.vs.append(s['comv'])
        if not ok: self.fell = True

    def done(self): return self.fell or self.w.t >= self.secs

    def ports(self):
        o = self.b.o; d = {k: o[i].copy() for i, k in enumerate(self.PORTS)}
        if self.b.legs is not None and hasattr(self.b.legs, 'val'): d['clocks'] = np.array(self.b.legs.val, float)
        return d

    def adder_io(self): return self.A.ra.copy(), self.A.rb.copy(), self.A.out.copy()

    def nudge(self, port, d): self.A.pend = getattr(self.A, 'pend', np.zeros((5, 2))) + np.eye(5)[self.PORTS.index(port)][:, None] * d

    def state_diff(self, other):
        """joint angles and all velocities x 0.1 (not the forward position: a nudge may move the walker along for good)"""
        return float(np.linalg.norm(np.concatenate([self.w.d.qpos[1:] - other.w.d.qpos[1:], 0.1 * (self.w.d.qvel - other.w.d.qvel)])))

    def truth(self):
        s = self.s; return dict(comv=np.array([s['comv']]), pitch=np.array([s['pitch'], s['pitchd']]))

    def vols(self):
        A = self.A; Ns = [s.N for s in A.st]; off = np.cumsum([0] + Ns); V = []
        for i, nm in enumerate(self.PORTS): V.append(strip_view(nm, A.st[i], _H(A, 'h', None, (off[i], off[i + 1]))))
        if self.b.legs is not None and hasattr(self.b.legs, 'c'):
            for j, c in enumerate(self.b.legs.c):
                if hasattr(c, 'st'): V.append(EN.VolView(f'clock{j}', c.st.W, c.st.A, c.st.isf, _H(c, 'h')))
        return V


_REC = []


def _rec_class():
    if not _REC:
        import board as BD

        class RecPartAdders(BD.PartAdders):
            def step(self, a, b):
                self.ra, self.rb = np.asarray(a, float).copy(), np.asarray(b, float).copy(); o = BD.PartAdders.step(self, a, b)
                p = getattr(self, 'pend', None)
                if p is not None: self.out = o + p; self.pend = None
                return self.out
        RecPartAdders.__module__ = __name__; globals()['RecPartAdders'] = RecPartAdders; _REC.append(RecPartAdders)
    return _REC[0]


# ==================================================================== seeing bug
class _Cap:
    """a ribbon whose last read-out is kept (for ports)"""
    def __init__(self, r): self.r = r; self.last = None
    def step(self, x, noise=0.0): self.last = self.r.step(x, noise); return self.last
    @property
    def h(self): return self.r.h


class _Hold:
    def __init__(self): self.v = 0.0
    def __call__(self, t): return self.v


class BugRig:
    def __init__(self, ns=8, bug='2222', sd=1, N=12, world_seed=100000, secs=60.0):
        import seebug as SB, bug as BG
        self.SB, self.BG = SB, BG; M = BG.M
        self.brain = BG.make(None, ns, mix=dict(zip(('wave', 'cord', 'leg', 'seek'), map(int, bug)))); self.seer = SB.Seer(sd, sd, N)
        self.brain.cord = _Cap(self.brain.cord); self.brain.wave = _Cap(self.brain.wave); self.hold = _Hold(); self.brain.steer = self.hold
        rng = np.random.default_rng(world_seed); self.rng = rng; e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi); self.e = e
        self.food = BG.new_food(rng, BG.NFOOD); self.eaten = 0; self.t = 0; self.steps = int(secs / BG.C.DT); self.s0 = 0.0; self.head = np.zeros(2); self.act = np.zeros((2 * ns, 2))

    def step(self):
        BG, M, e = self.BG, self.BG.M, self.e
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); self.head = head; eye = BG.SK.eyes(head, e.th, self.food)
        self.hold.v = self.seer.step(self.SB.ring_eyes(head, e.th, self.food, self.seer.N))
        self.act, self.s0 = self.brain.step(eye, e.a, e.h, e.side, e.sg); e.step(self.act)
        d = np.hypot(*(self.food - head).T); hit = d < BG.EAT
        if hit.any(): self.eaten += int(hit.sum()); self.food[hit] = BG.new_food(self.rng, int(hit.sum()))
        self.t += 1

    def done(self): return self.t >= self.steps

    def truth(self):
        d = self.food - self.head; i = int(np.argmin(np.hypot(*d.T))); a = math.atan2(d[i, 1], d[i, 0]) - self.e.th
        return dict(bear=np.array([math.cos(a), math.sin(a)]))

    def ports(self):
        cord = self.brain.cord.last; wave = self.brain.wave.last
        return dict(eye=self.seer.m[0].numpy().copy(), steer=np.array([self.hold.v]),
                    cord=(cord[0, :, 0].numpy().copy() if cord is not None else np.zeros(self.e.ns)),
                    legs=np.asarray(self.act, float).reshape(-1).copy())

    def nudge(self, port, d):
        if port == 'eye': self.seer.m = self.seer.m + torch.tensor(d, dtype=torch.float32)[None]
        elif port == 'steer': self.brain.s_out = self.brain.s_out + float(d[0])
        else: raise ValueError(port)

    def state_diff(self, other):
        """leg angles and heading (not the place)"""
        return float(np.linalg.norm(np.concatenate([self.e.a - other.e.a, [self.e.th - other.e.th]])))

    def vols(self):
        b, s = self.brain, self.seer; V = []
        for nm, r in (('eye', s.eye), ('eye_mirror', s.eyem), ('steer', s.st), ('cord', b.cord.r), ('wave', b.wave.r), ('clock', b.clock.R), ('legL', b.legL), ('legR', b.legR)):
            V.append(EN.VolView(nm, r.W, r.A, None, _H(r, 'h')))
        return V
