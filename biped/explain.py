"""Explain the lie instead of doubting it (log 2026-12-13, thread "Teach the growing toddler when to trust its soles").

The soles mislead in a lawful way: the centre of pressure sits where the weight is MINUS the body's height over
gravity times its horizontal acceleration (CoP = COM - (h/g) a). The trust gates (trust.py) threw moments away; a
learner that knows WHY its teacher errs can keep every moment, falls included.

ExplainingSense learns, during practice, the teacher as two parts:
    CoP offset  ~  Wm . features   +   B . a
where Wm is the body sense (joint angles -> where the weight is), the part the toddler keeps and uses, and B . a is
the "lie" term, fed by an acceleration cue a (2-D, horizontal, in g). Both are learned together by one RLS; no
constant h/g is given. After practice only Wm is kept: the sense in the loop is the plain BodySense.

Acceleration cues:
    head   the head's horizontal acceleration (a felt cue: otoliths), low-passed over LP_T body-times
    com    the true acceleration of the whole body's centre of mass (an oracle: the upper bound)
"""
import numpy as np
import mujoco

try:
    from . import growth_sense as GS
except ImportError:
    import growth_sense as GS

LP_T = 0.05
SOURCES = ('head', 'com')


class ExplainingSense(GS.BodySense):
    def __init__(self, n, Wmap, src):
        super().__init__(n, Wmap)
        assert src in SOURCES, src
        self.src = src
        self.B = np.zeros((len(GS.OUT), 2))
        self.Pfull = np.diag([0.1] * n + [10.0, 10.0])  # the lie's size is unknown: a wide prior (physics says ~ -h/L ~ -1)
        self.prev, self.a_lp = None, np.zeros(2)

    def reset_cue(self):
        self.prev, self.a_lp = None, np.zeros(2)

    def accel(self, body):
        m, d = body.model, body.data
        if self.src == 'head':
            v6 = np.zeros(6)
            mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, m.body('head').id, v6, 0)
            v = v6[3:5].copy()
        else:
            mujoco.mj_subtreeVel(m, d)
            v = d.subtree_linvel[1][:2].copy()
        if self.prev is None:
            self.prev = v
            return self.a_lp
        a = (v - self.prev) / self.dt / 9.81
        self.prev = v
        k = 1 - np.exp(-self.dt / (LP_T * self.T))
        self.a_lp = self.a_lp + k * (a - self.a_lp)
        return self.a_lp

    def bind(self, body):
        self.reset_cue()
        return super().bind(body)

    def learn(self, body, force_open=False, w=1.0):
        a = self.accel(body)
        t = GS.pressure_teacher(body, self.W)
        if t is None or w < 1e-3:
            return None
        t = t / self.L
        f = np.concatenate([GS.features(body), a])
        Wfull = np.hstack([self.Wm, self.B])
        e = t - Wfull @ f
        Pf = self.Pfull @ f
        k = w * Pf / (1.0 + w * (f @ Pf))
        Wfull = Wfull + np.outer(e, k)
        self.Pfull = self.Pfull - np.outer(k, Pf)
        n = self.Wm.shape[1]
        self.Wm, self.B = Wfull[:, :n], Wfull[:, n:]
        self.updates += 1
        return t
