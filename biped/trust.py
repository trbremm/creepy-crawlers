"""When should the toddler trust its soles? (log 2026-12-13, thread "Teach the growing toddler when to trust its soles")

The body sense (growth_sense.BodySense) learns where its weight is from the centre of pressure under its soles.
That teacher is only right while the body is still: the pressure centre runs ahead of the weight by the body's
horizontal acceleration (COM - CoP = -(h/g) a). While the toddler tips or falls the soles lie, and a learner that
believes them learns a biased map (seed 2, log 2026-12-13 05:25 and 06:56).

A Gate turns one felt cue into a trust weight w in [0, 1] for each tick's teacher (weighted RLS in
BodySense.learn). Every cue is scaled by its own running mean, so no cue carries a hand-set size:
    w = exp(-(c / (K * mean c))^2),  K = 2, mean over MEAN_T body-times.
Cues:
    none      w = 1 (believe the soles always: the old rule)
    tilt      hand reference: w = 1 while the TRUE pelvis tilt is under 5.7 deg, else 0 (PR 283's scaffold)
    gyro      the head's rotation speed (semicircular canals)
    otolith   the head's horizontal acceleration (otoliths, ignoring their tilt/acceleration ambiguity)
    soles     how fast the pressure centre moves (the soles' own unrest)
    surprise  how far the soles disagree with the sense's own prediction (self-trust)
    novel     how unfamiliar the felt pose is to the sense (its own leverage f'Pf: far from the poses it learned on)
"""
import numpy as np
import mujoco

try:
    from . import growth_sense as GS
except ImportError:
    import growth_sense as GS

K = 2.0
MEAN_T = 20.0
KINDS = ('none', 'tilt', 'gyro', 'otolith', 'soles', 'surprise', 'novel')


class Gate:
    def __init__(self, kind):
        assert kind in KINDS, kind
        self.kind = kind
        self.mean = None
        self.n = 0
        self.trust_sum = 0.0
        self.reset()

    def reset(self):
        """A fresh body after getting up: forget the previous velocity and pressure centre (keep the mean)."""
        self.prev = None

    def cue(self, body, sense):
        m, d = body.model, body.data
        if self.kind == 'gyro':
            v = np.zeros(6)
            mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, m.body('head').id, v, 1)
            return float(np.linalg.norm(v[:3])) * sense.T
        if self.kind == 'otolith':
            v = np.zeros(6)
            mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, m.body('head').id, v, 0)
            vh = v[3:5].copy()
            if self.prev is None:
                self.prev = vh
                return None
            a = (vh - self.prev) / sense.dt
            self.prev = vh
            return float(np.linalg.norm(a)) / 9.81
        if self.kind == 'soles':
            t = GS.pressure_teacher(body, sense.W)
            if t is None:
                self.prev = None
                return None
            if self.prev is None or self.prev.shape != t.shape:
                self.prev = t
                return None
            r = float(np.linalg.norm(t - self.prev)) / sense.L / (sense.dt / sense.T)
            self.prev = t
            return r
        if self.kind == 'surprise':
            t = GS.pressure_teacher(body, sense.W)
            if t is None:
                return None
            return float(np.linalg.norm(t / sense.L - sense.predict(body)))
        if self.kind == 'novel':
            f = GS.features(body)
            return float(f @ sense.P @ f)
        raise ValueError(self.kind)

    def __call__(self, body, sense):
        if self.kind == 'none':
            w = 1.0
        elif self.kind == 'tilt':
            w = float(body.data.xmat[body.model.body('pelvis').id].reshape(3, 3)[2, 2] >= np.cos(np.radians(5.7)))
        else:
            c = self.cue(body, sense)
            if c is None:
                return 1.0
            a = 1 - np.exp(-sense.dt / (MEAN_T * sense.T))
            self.mean = c if self.mean is None else self.mean + a * (c - self.mean)
            w = float(np.exp(-(c / (K * self.mean + 1e-12)) ** 2))
        self.n += 1
        self.trust_sum += w
        return w

    @property
    def mean_trust(self):
        return self.trust_sum / max(1, self.n)
