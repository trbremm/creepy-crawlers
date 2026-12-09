"""The layered biped (owner 12-09: "more stratified localized integrated parts ... a multiscale integration"; log 2026-12-09 joint layer).
  goal  layer  (adder 0 y): commanded speed, or the mark's pull clip(GT (mark - x), +-VMAX)
  body  layer  (adder 0 x): where to put the swing foot: A0 + CD d + CV (v - cmd)   (d = centre of mass ahead of the stance ankle)
               it sends the joints TARGET ANGLES only: swing thigh to that angle in the world, stance hip so the torso leans P0,
               knees folded (Q_LIFT) or straight (Q_STAND) as the leg layer says, swing foot flat, stance ankle 0 (+ push-off)
  leg   layer  (biped/brain.py ClockLegs, every 10 ms): which leg stands, when the knee folds; each leg's own clock
               (CLOCK=hand: exact leak; CLOCK=delay: the shelf relay chain)
  joint layer  (adders 1-3, every 2 ms): six servos of ONE form, torque = G_group (K (target - q) - D qdot), the same two numbers
               K, D for every joint and a muscle size G per joint kind (hip, knee, ankle); left and right are the same servo (mirror).
               JOINTS=own gives each joint kind its own K, D (the control: is one joint cell enough?).
               Ankle push-off reflex (local): stance target -PUSH max(0, -alpha_st - PUSH_A): the foot pushes when the leg is far behind.
Each layer hears only its neighbours: the joints never see the body's state, the body never sends torques."""
import os
import numpy as np
import board as BD, brain as BR
from world import DT

LAYERS = dict(A0=0.47, CD=0.33, CV=0.15, P0=0.11, Q_STAND=0.0, Q_LIFT=-1.08, K=1.0, D=0.1, GH=2.5, GK=5.0, GA=0.9,
              KH=2.5, DH=0.25, KK=6.6, DK=0.17, KA=0.82, DA_=0.08, PUSH=0.0, PUSH_A=0.2, GT=0.8, VMAX=1.0, C_MIN=0.40, C_MAX=0.14, C_LIFT=0.38)
JOINTS = os.environ.get('JOINTS', 'shared')
from world import ARMS
# arms (owner 12-09: "add arms to the biped, for balance"): the shoulders are two more servos of the same joint form (muscle size GS;
# JOINTS=own: KS, DS). The body layer sends their target, arm angle in the world beta (+ = forward):
#   beta* = -ASW alpha_same_side (counter-swing against the leg) + AV (v - cmd) + AP (pitch - P0)  (balance: swing the arms to make up)
LAYERS.update(GS=0.5, KS=0.5, DS=0.05, ASW=0.0, AV=0.0, AP=0.0)


class Layered:
    n = 5 if ARMS else 4

    def __init__(self, adders, g=None):
        self.A = adders; self.g = {**LAYERS, **(g or {})}; self.o = np.zeros((self.n, 2)); self.trace = {}; self.steps = []; self.ts = 0.0
        self.speed, self.target = 0.0, None
        self.legs = BR.ClockLegs(self.g, os.environ.get('CLOCK', 'hand'), int(os.environ.get('CLOCKSEED', '3')), float(os.environ.get('M', '1')))
        self.st = 0; self.S = np.full((self.n, 2), BD.IN); self.S[0] = (2.0, 0.4)      # placement scale 2 (PIN), goal 0.4 per m/s

    def servo(self):
        g = self.g
        if JOINTS == 'own': return [(g['KH'], g['DH'], 1.0), (g['KK'], g['DK'], 1.0), (g['KA'], g['DA_'], 1.0), (g['KS'], g['DS'], 1.0)][:self.n - 1]
        return [(g['K'], g['D'], g['GH']), (g['K'], g['D'], g['GK']), (g['K'], g['D'], g['GA']), (g['K'], g['D'], g['GS'])][:self.n - 1]

    def __call__(self, s):
        g = self.g; o = self.o / self.S
        k, lift = self.legs(s, self.st); j = 1 - k; self.ts += DT
        if k != self.st: self.steps.append((round(self.ts, 3), self.st)); self.st = k; self.ts = 0.0
        # goal and body layers (adder 0): placement in x, the mark's pull in y
        cmd = self.speed if self.target is None else float(o[0, 1])
        d = s['comx'] - s['ank'][k]; place = g['A0'] + o[0, 0]
        a = np.zeros((self.n, 2)); b = np.zeros((self.n, 2))
        a[0, 0], b[0, 0] = g['CD'] * d, g['CV'] * (s['comv'] - cmd)
        if self.target is not None: a[0, 1] = np.clip(g['GT'] * (self.target - s['comx']), -g['VMAX'], g['VMAX'])
        # targets for the joints (q = joint angle; hip q = alpha + pitch)
        qt = np.zeros((3, 2))                                                     # rows hip, knee, ankle; columns right, left
        qt[0, j] = place + s['pitch']; qt[0, k] = s['alpha'][k] + g['P0']
        qt[1, j] = g['Q_LIFT'] if lift[j] else g['Q_STAND']; qt[1, k] = g['Q_STAND']
        qt[2, j] = s['pitch'] - s['hip'][j] - s['knee'][j]
        qt[2, k] = -g['PUSH'] * max(0.0, -s['alpha'][k] - g['PUSH_A'])
        q = [s['hip'], s['knee'], s['ankle']]; qd = [s['hipd'], s['kneed'], s['ankled']]
        if ARMS:
            beta = -g['ASW'] * s['alpha'] + g['AV'] * (s['comv'] - cmd) + g['AP'] * (s['pitch'] - g['P0'])
            qt = np.vstack([qt, beta + s['pitch']]); q.append(s['sh']); qd.append(s['shd'])
        for r, (K, D, G) in enumerate(self.servo()):
            a[1 + r] = K * (qt[r] - q[r]); b[1 + r] = -D * qd[r]
        a, b = np.clip(self.S * a, -.5, .5), np.clip(self.S * b, -.5, .5)
        self.o = self.A.step(a, b); o = self.o / self.S
        G = [x[2] for x in self.servo()]; u = np.zeros(8 if ARMS else 6)
        for leg in (0, 1):
            for r in range(3): u[3 * leg + r] = G[r] * o[1 + r, leg]
            if ARMS: u[6 + leg] = G[3] * o[4, leg]
        self.trace = dict(st=k, d=d, place=float(place), cmd=float(cmd))
        return u
