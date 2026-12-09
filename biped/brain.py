"""Biped brains on the adder board (biped/board.py). Gains are in actuator units (1 = 100 N m) per radian or per rad/s, or per metre.

STAND (school 1): both feet down. 3 adders.
  BAL    x: ankles   = -KA (comx - mid of the ankles) - KAV comv           (lean the body back over the feet with the ankles)
         y: torso    =  KT (P0 - pitch)                - KTD pitchd        (the torque the torso needs; hips deliver it)
  KNEES  x/y: knee k =  KK (Q_STAND - knee_k)          - KKD kneed_k       (straight legs)
  HIPS   x/y: hip k  = (torso / 2, from BAL.y)         + KS (spread - (alpha_k - mean alpha))  (half the torso torque each; keep the stance)
WALK (school 2, a SIMBICON-style gait: Yin, Loken, van de Panne 2007). 4 adders.
  PLACE  x: swing target = A0 + CD d + CV comv          d = comx - stance ankle x  (step further when the body runs ahead)
         y: torso        = KT (P0 - pitch) - KTD pitchd
  SWING  x: swing hip    = KH (target - alpha_sw) - KHD alphad_sw     (target from PLACE.x one tick ago)
         y: swing knee   = KK (QSW - knee_sw) - KKD kneed_sw          (QSW = Q_LIFT in the first part of the swing, else Q_STAND)
  KNEE   x: stance knee  = KK (Q_STAND - knee_st) - KKD kneed_st
         y: swing ankle  = KF (foot flat - ankle_sw) - KFD ankled_sw
  STANCE x: stance ankle = KF (0 - ankle_st) - KFD ankled_st
         y: stance hip   = torso (PLACE.y) - swing hip (SWING.x, through a half-turn seam)
  Gait switch (HAND RULE, scaffolding): swing becomes stance when the swing foot touches after TMIN, or at TMAX."""
import os, math, json
import numpy as np
import board as BD
from world import DT

FOOT_MID = 0.1                         # the foot runs 0.2 m forward of the ankle: stand over its middle
STAND = dict(FOOT_MID=FOOT_MID, KA=1.2, KAV=0.4, KT=3.0, KTD=0.3, P0=0.0, KK=3.0, KKD=0.2, Q_STAND=-0.05, KS=1.0)
WALK = dict(A0=0.45, CD=0.5, CV=0.25, KT=3.0, KTD=0.3, P0=0.05, KH=3.0, KHD=0.3, KK=3.0, KKD=0.2, Q_STAND=-0.05, Q_LIFT=-1.1,
            LIFT=0.5, KF=1.0, KFD=0.1, TMIN=0.22, TMAX=0.6)


class Stand:
    n = 3
    def __init__(self, adders, g=None):
        self.A = adders; self.g = dict(STAND, **(g or {})); self.o = np.zeros((3, 2)); self.spread = None; self.trace = {}

    def __call__(self, s):
        g, o, I = self.g, self.o, BD.IN
        if self.spread is None: self.spread = s['alpha'] - s['alpha'].mean()
        a = np.zeros((3, 2)); b = np.zeros((3, 2)); mid = s['ank'].mean() + g['FOOT_MID']
        a[0] = (-g['KA'] * (s['comx'] - mid), g['KT'] * (g['P0'] - s['pitch'])); b[0] = (-g['KAV'] * s['comv'], -g['KTD'] * s['pitchd'])
        a[1] = g['KK'] * (g['Q_STAND'] - s['knee']); b[1] = -g['KKD'] * s['kneed']
        a[2] = 0.5 * o[0, 1] / I * np.ones(2); b[2] = g['KS'] * (self.spread - (s['alpha'] - s['alpha'].mean()))
        self.o = self.A.step(np.clip(I * a, -.5, .5), np.clip(I * b, -.5, .5)); o = self.o / I
        u = np.zeros(6); u[0], u[3] = o[2]; u[1], u[4] = o[1]; u[2] = u[5] = o[0, 0]
        return u


GOTO = dict(GT=0.8, VMAX=1.0, DQ=0.2, DA=0.3, C_MIN=0.40, C_MAX=0.14, C_LIFT=0.38)   # C_LIFT from a grid on worlds 911-912 with the delay clock (log)


class LocalLegs:
    """Leg layer, hand probe (scaffolding and teacher for the leg school). Each leg is a stance/swing unit that hears only its own
    load (foot touch) and hip angle, and its neighbour's state and hip angle (Cruse-style coordination rules, no timer):
      swing -> stance: my foot touches down at least DA rad ahead of the other leg (I landed in front)
      stance -> swing: the other leg is in stance and is ahead of me (it took the load in front of me)"""
    def __init__(self, g): self.g = g; self.s = np.array([1, 0])                # 1 = stance; start: right stands, left swings
    def __call__(self, s, k):
        a, t, st = s['alpha'], s['touch'], self.s.copy()
        for i in (0, 1):
            o = 1 - i
            if st[i] == 0 and t[i] > 0 and a[i] - a[o] > self.g['DA']: self.s[i] = 1
        for i in (0, 1):
            o = 1 - i
            if st[i] == 1 and self.s[o] == 1 and a[o] > a[i]: self.s[i] = 0
        if self.s.sum() == 0: self.s[k] = 1                                     # never both in the air by decision
        new = k if self.s[k] == 1 and (self.s[1 - k] == 0 or a[k] > a[1 - k]) else 1 - k
        return new, [a[i] < self.g.get('A0', 0.45) - self.g['DQ'] for i in (0, 1)]


LEGTICK = int(os.environ.get('LEGTICK', '5'))          # the leg layer ticks every LEGTICK physics steps (10 ms): a slower layer


class HoldClock:
    """one leg's swing clock: hm = max(m, 0.97 hm), ticked every LEGTICK steps. kind 'hand' = exact; 'part' = the shelf hold cell
    hold_d97_avg_s<seed> run as its mirror pair at density m (library/commit.py, antscan PairCell)"""
    def __init__(self, kind='hand', seed=2, m=1.0, rng=None):
        self.kind, self.hm = kind, 0.0
        if kind == 'part':
            import torch, sys
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library'))
            import lib, density as DN
            DN.KEEP_HEAR = False; name = f'hold_d97_avg_s{seed}'; meta = lib.meta(name); p = lib.load(name); self.torch = torch
            self.st = DN.DenseStrip([None if x == 'F' else p for x in meta['port']['slots']], m, True, rng or np.random.default_rng(7)); self.h = self.st.zeros(2)
    def step(self, x):
        if self.kind == 'hand': self.hm = max(x, 0.97 * self.hm); return self.hm
        t = self.torch
        with t.no_grad():
            f = t.tensor([[[x, 0.0]], [[-x, 0.0]]], dtype=t.float32); self.h, a = self.st.step(self.h, f); o = a[:, 1, 0]
        self.hm = float(0.5 * (o[0] - o[1])); return self.hm


class DelayClock:
    """one leg's swing clock as a SHAPE, not a trained timer: the shelf relay chain (relay_avg_s3, a travelling signal) of N slices,
    ticked every DTICK leg ticks. The swing flag enters at its head; the time since lift is how far the front has run: the number of
    consecutive slices from the head whose arrow x > 0.5 (reading a ruler). Returned as 0.97^(slices x ticks per slice) so it
    plugs into the same thresholds as the exact clock."""
    def __init__(self, kind='part', seed=3, m=1.0, rng=None, n=None):
        import torch, sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library'))
        import lib, density as DN
        DN.KEEP_HEAR = False; self.torch = torch; self.n = n or int(os.environ.get('DELAYN', '34')); self.k = int(os.environ.get('DTICK', '2'))
        name = os.environ.get('RELAYPART', f'relay_avg_s{seed}' if kind == 'part' else kind)   # RELAYPART=frelay_L1H3_s3: field relay (log 2026-12-09 integration)
        if lib.meta(name).get('field'):
            import fieldpart as FPT; self.st = FPT.CloudStrip([None] + [FPT.load(name)] * self.n, m, rng or np.random.default_rng(9))
        else: self.st = DN.DenseStrip([None] + [lib.load(name)] * self.n, m, True, rng or np.random.default_rng(9))
        self.h = self.st.zeros(1); self.i = 0; self.run = 0
    def step(self, x):
        if self.i % self.k == 0:
            t = self.torch
            with t.no_grad():
                self.h, ar = self.st.step(self.h, t.tensor([[[x, 0.0]]], dtype=t.float32)); v = ar[0, 1:, 0].numpy()
            on = v > 0.5; self.run = int(np.argmin(on)) if not on.all() else len(on)
        self.i += 1
        return 0.97 ** (self.run * self.k)


class ClockLegs:
    """Leg layer from shelf parts: each leg owns a swing clock (the shelf HOLD cell: set to 1 when the leg lifts, then it fades 3% per
    leg tick). Local rules on its own clock and touch, and one message from the neighbour:
      swing -> stance: my foot touches and my clock has faded below C_MIN (not a scuff right after lift-off), or it falls below C_MAX (timeout)
      stance -> swing: my neighbour just became stance (it took the load)
      knee folds while my clock is above C_LIFT.   Timescale: the leg layer ticks every 10 ms; the joints and adders every 2 ms."""
    def __init__(self, g, kind='hand', seed=2, m=1.0):
        mk = (lambda i: DelayClock('part', seed, m, np.random.default_rng(70 + i))) if kind == 'delay' else (lambda i: HoldClock(kind, seed, m, np.random.default_rng(70 + i)))
        self.g = g; self.c = [mk(i) for i in (0, 1)]; self.n = 0; self.stance = 0; self.held = kind == 'delay'
        self.pulse = [0.0, 1.0]; self.val = [0.0, 0.0]                         # the left leg starts in swing
    def __call__(self, s, k):
        if self.n % LEGTICK == 0:
            if self.held: self.val = [self.c[i].step(1.0 if i != self.stance else 0.0) for i in (0, 1)]   # delay line: the flag is held while swinging
            else: self.val = [self.c[i].step(self.pulse[i]) for i in (0, 1)]; self.pulse = [0.0, 0.0]
        self.n += 1; g, j = self.g, 1 - self.stance
        if (s['touch'][j] > 0 and self.val[j] < g['C_MIN']) or self.val[j] < g['C_MAX']:
            self.stance = j; self.pulse[1 - j] = 1.0; self.val[1 - j] = 1.0   # the old stance leg lifts: its clock restarts
        return self.stance, [v > g['C_LIFT'] for v in self.val]


LEGS = dict(local=LocalLegs, clock=lambda g: ClockLegs(g, os.environ.get('CLOCK', 'hand'), int(os.environ.get('CLOCKSEED', '3')), float(os.environ.get('M', '1'))))        # school 3: commanded speed = clip(GT (mark - x), +-VMAX), through one more adder (its arrow x = 0.4 per m/s)


class Walk:
    n = 5
    def __init__(self, adders, g=None):
        self.A = adders; self.g = {**WALK, **GOTO, **(g or {})}; self.o = np.zeros((5, 2)); self.st = 0; self.ts = 0.0; self.steps = []; self.trace = {}
        self.speed = 0.0                                      # speed command (school 2): the placement law brakes toward it
        self.effort = None                                    # effort layer (biped/effort.py): a slow body-layer level E from the speed shortfall
        self.target = None                                    # a mark to walk to (school 3): replaces the speed command
        self.legs = LEGS.get(os.environ.get('SWITCH', 'hand'), lambda g: None)(self.g)   # leg layer (log 2026-12-09 leg layer)
        # input scale per adder component (arrow per unit). PIN: the placement sum gets its own, larger scale, and the constant A0 is added
        # after the adder (PIN=0 restores round 2's wiring: A0 inside the sum, scale IN). Same law; the part's error matters 8x less.
        self.S = np.full((5, 2), BD.IN); self.pin = float(os.environ.get('PIN', '2.0'))
        if self.pin: self.S[0, 0] = self.pin

    def __call__(self, s):
        g, I = self.g, BD.IN; o = self.o / self.S; A0in = 0.0 if self.pin else g['A0']
        target = (g['A0'] if self.pin else 0.0) + o[0, 0]             # where to put the swing foot (rad), from the placement adder one tick ago
        k = self.st; j = 1 - k; self.ts += DT
        if self.legs is None:                                                   # hand rule: a timer and a touch, for the whole body
            swap = (self.ts > g['TMIN'] and s['touch'][j] > 0) or self.ts > g['TMAX']
        else:                                                                   # leg layer: each leg decides from its own load and hip angle
            st_new, self.lift = self.legs(s, k); swap = st_new != k
        if swap:
            self.steps.append((round(self.ts, 3), k)); self.st = k = j; j = 1 - k; self.ts = 0.0
        d = s['comx'] - s['ank'][k]
        a = np.zeros((5, 2)); b = np.zeros((5, 2))
        cmd = self.speed if self.target is None else float(self.o[4, 0]) / 0.4      # the mark adder's arrow (scale 0.4)
        E = self.effort(s, cmd) if self.effort is not None else 0.0          # effort: asks for more speed (KE_V), leans into it (KE_P), steps shorter (KE_A)
        up = E >= 0; kp = g.get('KE_P', 0.0) if up else g.get('KE_PD', g.get('KE_P', 0.0)); ka = g.get('KE_A', 0.0) if up else g.get('KE_AD', g.get('KE_A', 0.0))
        cv = cmd + g.get('KE_V', 0.0) * E; p0 = g['P0'] + kp * E
        a[0] = (A0in - ka * E + g['CD'] * d, g['KT'] * (p0 - s['pitch'])); b[0] = (g['CV'] * (s['comv'] - cv), -g['KTD'] * s['pitchd'])
        if self.legs is None: lift = self.ts < g['LIFT'] * g['TMIN'] * 2
        else: lift = self.lift[j] if hasattr(self, 'lift') else True          # leg layer: the swing leg's own unit says when the knee folds
        qsw = g['Q_LIFT'] if lift else g['Q_STAND']
        a[1] = (g['KH'] * (target - s['alpha'][j]), g['KK'] * (qsw - s['knee'][j])); b[1] = (-g['KHD'] * s['alphad'][j], -g['KKD'] * s['kneed'][j])
        flat = s['pitch'] - s['hip'][j] - s['knee'][j]
        a[2] = (g['KK'] * (g['Q_STAND'] - s['knee'][k]), g['KF'] * (flat - s['ankle'][j])); b[2] = (-g['KKD'] * s['kneed'][k], -g['KFD'] * s['ankled'][j])
        a[3] = (g['KF'] * (g.get('KE_F', 0.0) * E - s['ankle'][k]), o[0, 1]); b[3] = (-g['KFD'] * s['ankled'][k], -o[1, 0])
        a, b = np.clip(self.S * a, -.5, .5), np.clip(self.S * b, -.5, .5)
        if self.target is not None: a[4, 0] = 0.4 * np.clip(g['GT'] * (self.target - s['comx']), -g['VMAX'], g['VMAX'])   # the mark's pull, capped at VMAX
        self.o = self.A.step(a, b); o = self.o / self.S
        u = np.zeros(6)
        u[3 * j + 0], u[3 * j + 1], u[3 * j + 2] = o[1, 0], o[1, 1], o[2, 1]
        u[3 * k + 0], u[3 * k + 1], u[3 * k + 2] = o[3, 1], o[2, 0], o[3, 0]
        self.trace = dict(st=k, d=d, place=float((g['A0'] if self.pin else 0.0) + o[0, 0]), cmd=cmd, E=E)
        return u
