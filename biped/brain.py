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


GOTO = dict(GT=0.8, VMAX=1.0)        # school 3: commanded speed = clip(GT (mark - x), +-VMAX), through one more adder (its arrow x = 0.4 per m/s)


class Walk:
    n = 5
    def __init__(self, adders, g=None):
        self.A = adders; self.g = dict(WALK, **GOTO, **(g or {})); self.o = np.zeros((5, 2)); self.st = 0; self.ts = 0.0; self.steps = []; self.trace = {}
        self.speed = 0.0                                      # speed command (school 2): the placement law brakes toward it
        self.target = None                                    # a mark to walk to (school 3): replaces the speed command
        # input scale per adder component (arrow per unit). PIN: the placement sum gets its own, larger scale, and the constant A0 is added
        # after the adder (PIN=0 restores round 2's wiring: A0 inside the sum, scale IN). Same law; the part's error matters 8x less.
        self.S = np.full((5, 2), BD.IN); self.pin = float(os.environ.get('PIN', '2.0'))
        if self.pin: self.S[0, 0] = self.pin

    def __call__(self, s):
        g, I = self.g, BD.IN; o = self.o / self.S; A0in = 0.0 if self.pin else g['A0']
        target = (g['A0'] if self.pin else 0.0) + o[0, 0]             # where to put the swing foot (rad), from the placement adder one tick ago
        k = self.st; j = 1 - k; self.ts += DT
        if (self.ts > g['TMIN'] and s['touch'][j] > 0) or self.ts > g['TMAX']:
            self.steps.append((round(self.ts, 3), k)); self.st = k = j; j = 1 - k; self.ts = 0.0
        d = s['comx'] - s['ank'][k]
        a = np.zeros((5, 2)); b = np.zeros((5, 2))
        cmd = self.speed if self.target is None else float(self.o[4, 0]) / 0.4      # the mark adder's arrow (scale 0.4)
        a[0] = (A0in + g['CD'] * d, g['KT'] * (g['P0'] - s['pitch'])); b[0] = (g['CV'] * (s['comv'] - cmd), -g['KTD'] * s['pitchd'])
        qsw = g['Q_LIFT'] if self.ts < g['LIFT'] * g['TMIN'] * 2 else g['Q_STAND']
        a[1] = (g['KH'] * (target - s['alpha'][j]), g['KK'] * (qsw - s['knee'][j])); b[1] = (-g['KHD'] * s['alphad'][j], -g['KKD'] * s['kneed'][j])
        flat = s['pitch'] - s['hip'][j] - s['knee'][j]
        a[2] = (g['KK'] * (g['Q_STAND'] - s['knee'][k]), g['KF'] * (flat - s['ankle'][j])); b[2] = (-g['KKD'] * s['kneed'][k], -g['KFD'] * s['ankled'][j])
        a[3] = (g['KF'] * (0 - s['ankle'][k]), o[0, 1]); b[3] = (-g['KFD'] * s['ankled'][k], -o[1, 0])
        a, b = np.clip(self.S * a, -.5, .5), np.clip(self.S * b, -.5, .5)
        if self.target is not None: a[4, 0] = 0.4 * np.clip(g['GT'] * (self.target - s['comx']), -g['VMAX'], g['VMAX'])   # the mark's pull, capped at VMAX
        self.o = self.A.step(a, b); o = self.o / self.S
        u = np.zeros(6)
        u[3 * j + 0], u[3 * j + 1], u[3 * j + 2] = o[1, 0], o[1, 1], o[2, 1]
        u[3 * k + 0], u[3 * k + 1], u[3 * k + 2] = o[3, 1], o[2, 0], o[3, 0]
        self.trace = dict(st=k, d=d, place=float((g['A0'] if self.pin else 0.0) + o[0, 0]), cmd=cmd)
        return u
