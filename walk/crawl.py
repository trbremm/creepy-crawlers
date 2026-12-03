"""A many-legged crawler seen from above (the owner's "spider in 2D"). No balance: the body cannot fall, so what must be
learned is the coordination between legs. Numpy only, any even number of legs.

Body: a rigid bar with n/2 leg pairs along it. Position (x, y) and heading in the plane.
Leg i (pair i // 2; left if i is even, right if odd) has two joints:
  swing a in [-AMAX, AMAX] rad: the leg rotates in the plane about its hip (a > 0 = foot towards the front);
  lift  h in [0, 1]: foot on the ground when h is low (grip 1 below 0.3, 0 above 0.5, linear between).
Action: 2 numbers per leg in [-1, 1] = swing velocity and lift velocity (scaled by VA, VH).
Physics (quasi-static, friction dominated): each step the body takes the velocity (forward, sideways, turn) that makes the
gripping feet slip least (weighted least squares). If the centre of the body is not inside the polygon of gripping feet, the
belly rests on the ground and drags (weight BELLY), so legs must share the support: this is what makes gaits matter.
A missing leg (alive[i] = False) never grips.
Per-leg sensors (local): swing, lift, grip. Body sensors: forward speed, sideways speed, turn rate, belly on ground.
step() -> (leg (n, 3), body (4,), info).
Slopes and claws (owner, LOG 2026-12-02; both zero by default, which leaves everything above unchanged):
  env.pull = (fx, fy), a force in the world frame (gravity on a slope = -GRAV * gradient of the height). It enters the same least
     squares, so the body slides downhill at pull / (total grip weight): few feet down = more sliding; belly down = it holds.
  env.claw = per-leg numbers in [0, 1] (or one number for all). A clawed foot on the ground holds CLAWK times harder (grip weight
     * (1 + CLAWK * claw)), but it lets go slowly: its lift speed is cut by CLAWSLOW * claw.
Pinned practice (owner, LOG 2026-12-02): env.pin = True holds the body centre in place, like a pin through it; the body can only
  turn. The same least squares is solved for the turn rate alone, so feet that push forward or backward just slip.
Self collision (owner, LOG 2026-12-02; env SELFCOL=1 or env.selfcol = True, off by default so earlier results stand):
  neighbouring legs on the same side cannot cross. If the front leg's foot would come within MINSEP (0.15) of the foot behind it
  (measured along the body), the swing that closes the gap is blocked for that step: the front leg cannot swing further back,
  the rear leg cannot swing further forward. info['selfhit'] = number of leg pairs blocked this step."""
import numpy as np
DT, AMAX, VA, VH, LEG, BELLY = 0.02, 0.6, 6.0, 10.0, 1.0, 30.0
import os
GRAV, CLAWK, CLAWSLOW = 10.0, 3.0, 0.7
MINSEP, SELFCOL = 0.15, int(os.environ.get('SELFCOL', '0'))
BSCALE = int(os.environ.get('BELLYSCALE', '0'))   # 1 = belly drag grows with the number of legs: BELLY * n / 6 (REVIEW 2026-12-01 23:20); 0 = fixed (all results before that)


class Crawler:
    def __init__(self, n_legs=6, length=None, width=0.6):
        assert n_legs % 2 == 0; self.n = n = n_legs; P = n // 2; length = length or 0.8 * (P - 1)
        self.side = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)
        self.hip = np.stack([np.repeat(np.linspace(length / 2, -length / 2, P), 2), self.side * width / 2], 1)   # pair 0 at the front
        self.alive = np.ones(n, bool); self.pull = np.zeros(2); self.claw = np.zeros(n); self.selfcol = bool(SELFCOL); self.pin = False; self.reset()

    def reset(self, seed=None):
        rng = np.random.default_rng(seed); self.pos = np.zeros(2); self.th = 0.0
        self.a = rng.uniform(-0.1, 0.1, self.n) if seed is not None else np.zeros(self.n); self.h = np.zeros(self.n); self.t = 0
        return self._obs(np.zeros(3), False)

    def feet(self):
        """Foot positions in the body frame, (n, 2)."""
        return self.hip + LEG * np.stack([np.sin(self.a), self.side * np.cos(self.a)], 1)

    def grip(self):
        return np.clip((0.5 - self.h) / 0.2, 0, 1) * self.alive

    def _obs(self, v, belly):
        return np.stack([self.a / AMAX, self.h * 2 - 1, self.grip()], 1), np.array([v[0], v[1], v[2], float(belly)])

    def step(self, action):
        act = np.clip(np.asarray(action, float).reshape(self.n, 2), -1, 1)
        a2 = np.clip(self.a + VA * act[:, 0] * DT, -AMAX, AMAX); h2 = np.clip(self.h + VH * act[:, 1] * np.where(act[:, 1] > 0, 1 - CLAWSLOW * self.claw, 1.0) * DT, 0, 1)
        nhit = 0
        for i in range(self.n - 2):                                # leg i + 2 is the next one back on the same side
            if self.hip[i, 0] + LEG * np.sin(a2[i]) - self.hip[i + 2, 0] - LEG * np.sin(a2[i + 2]) < MINSEP:
                nhit += 1
                if self.selfcol: a2[i] = max(a2[i], self.a[i]); a2[i + 2] = min(a2[i + 2], self.a[i + 2])
        adot = (a2 - self.a) / DT; p = self.feet(); w = self.grip(); g0 = w
        u = LEG * adot[:, None] * np.stack([np.cos(self.a), -self.side * np.sin(self.a)], 1)      # foot velocity relative to the body
        st = p[g0 > 0.5]; belly = True; w = g0 * (1 + CLAWK * self.claw)
        if len(st) >= 3:                                                                         # body centre inside the support polygon?
            ang = np.sort(np.arctan2(st[:, 1], st[:, 0])); gaps = np.diff(np.concatenate([ang, [ang[0] + 2 * np.pi]])); belly = gaps.max() >= np.pi
        # minimise sum_i w_i |v + om * J p_i + u_i|^2 + belly drag, over (vx, vy, om); J p = (-py, px)
        Jp = np.stack([-p[:, 1], p[:, 0]], 1); A = np.zeros((3, 3)); b = np.zeros(3)
        A[0, 0] = A[1, 1] = w.sum(); A[0, 2] = A[2, 0] = (w * Jp[:, 0]).sum(); A[1, 2] = A[2, 1] = (w * Jp[:, 1]).sum(); A[2, 2] = (w * (Jp ** 2).sum(1)).sum()
        b[:2] = -(w[:, None] * u).sum(0); b[2] = -(w * (Jp * u).sum(1)).sum()
        c, s = np.cos(self.th), np.sin(self.th); b[:2] += np.array([c * self.pull[0] + s * self.pull[1], -s * self.pull[0] + c * self.pull[1]])
        A += np.diag([1e-6, 1e-6, 1e-6]) + (np.eye(3) * BELLY * (self.n / 6 if BSCALE else 1) if belly else 0)
        v = np.array([0.0, 0.0, b[2] / A[2, 2]]) if self.pin else np.linalg.solve(A, b); c, s = np.cos(self.th), np.sin(self.th)
        slip = float((w * ((v[:2] + v[2] * Jp + u) ** 2).sum(1)).sum())
        self.pos = self.pos + DT * np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]]); self.th += DT * v[2]; self.a, self.h = a2, h2; self.t += 1
        leg, body = self._obs(v, belly)
        return leg, body, dict(x=self.pos[0], y=self.pos[1], heading=self.th, belly=belly, slip=slip, selfhit=nhit, effort=float((act ** 2).mean()))


def hand_gait(env, phase_of_leg, freq=1.5, steps=500, seed=0):
    """A hand-written gait for checking the simulator: leg i follows a cosine sweep at phase phase_of_leg[i], foot down on the backstroke."""
    leg, body = env.reset(seed); bel = 0
    for t in range(steps):
        ph = 2 * np.pi * freq * t * DT + phase_of_leg; ta = 0.8 * AMAX * np.cos(ph); th = (np.sin(ph) < 0).astype(float)   # backstroke while sin > 0
        act = np.stack([(ta - env.a) / (VA * DT), (th - env.h) / (VH * DT)], 1); leg, body, info = env.step(act); bel += info['belly']
    return info['x'], info['y'], info['heading'], bel / steps


if __name__ == '__main__':
    for n in (4, 6, 8):
        e = Crawler(n); i = np.arange(n); pair = i // 2
        gaits = {'alternating (neighbours in antiphase)': np.pi * ((pair + i % 2) % 2), 'all legs together': np.zeros(n),
                 'wave along the body': 2 * np.pi * pair / (n // 2) + np.pi * (i % 2), 'random phases': np.random.default_rng(1).uniform(0, 2 * np.pi, n)}
        for name, ph in gaits.items():
            x, y, th, bel = hand_gait(e, ph); print(f'{n} legs  {name:38s} x {x:6.2f} m  y {y:5.2f}  heading {th:5.2f} rad  belly down {bel:4.0%}')
    e = Crawler(6); e.alive[2] = False; i = np.arange(6)
    x, y, th, bel = hand_gait(e, np.pi * ((i // 2 + i % 2) % 2)); print(f'6 legs, left middle leg removed, alternating gait: x {x:6.2f} m  y {y:5.2f}  heading {th:5.2f} rad  belly down {bel:4.0%}')
