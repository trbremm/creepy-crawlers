"""Local signed drive deformation with a finite space-time contact kernel."""
import math
import numpy as np


class Material:
    def __init__(self, xyz, *, step=.01, plastic=True, space=True, time=True):
        xyz = np.asarray(xyz, float)
        if xyz.ndim != 2 or xyz.shape[1] != 3 or not len(xyz) or not np.isfinite(xyz).all():
            raise ValueError("expected finite XYZ sites")
        if not .001 <= step <= .01:
            raise ValueError("step outside 1–10 ms")
        self.step, self.plastic, self.space, self.time = step, plastic, space, time
        self.d2 = ((xyz[:, None]-xyz)**2).sum(-1)
        self.rest = np.zeros(len(xyz))
        self.bend = self.rest.copy()
        # Midpoints of previous emission intervals. Maximum support is 100 ms.
        self.age = step * (1 + np.arange(math.ceil(.1/step)))[:, None]
        self.waves = np.zeros((len(self.age), len(xyz)))
        self.shapes = self.waves.copy()

    def advance(self, load, seconds):
        x = np.asarray(load, float)
        n = round(seconds/self.step)
        if n < 1 or not math.isclose(n*self.step, seconds, abs_tol=1e-12):
            raise ValueError("duration must span whole material steps")
        if x.shape != self.rest.shape or not np.all(abs(x) <= 1):
            raise ValueError("one finite signed load per site in [-1,1]")
        for _ in range(n):
            self._tick(x)
        return self.bend.copy()

    def _tick(self, x):
        # Emitted stretch sets delay and width. A receiver can still dilate.
        if self.waves.any():
            s = self.shapes if self.time else 0
            width = .02 + .01*s
            section = 1 - ((self.age - .04 - .03*s)/width)**2
            reach = .65 + .25*(self.shapes[:, None, :] + abs(self.bend)[None, :, None]) if self.space else .65
            w = np.maximum(section[:, None, :] - self.d2/reach**2, 0)**2
            w *= (self.step/width) if not self.time else (self.step/width)[:, None, :]
            incoming = (w*self.waves[:, None, :]).sum((0, 2))/(.25+w.sum((0, 2)))
        else:
            incoming = 0
        target = np.clip(self.rest + .75*x + .25*incoming, -1, 1)
        self.bend += -math.expm1(-self.step/.08)*(target-self.bend)
        strain = self.bend-self.rest
        if self.plastic:
            excess = np.sign(strain)*np.maximum(abs(strain)-.3, 0)
            # Release closes the write gate even while earlier waves arrive.
            self.rest = np.clip(self.rest - math.expm1(-self.step/.4)*abs(x)*excess, -.35, .35)
        self.shapes[1:] = self.shapes[:-1]
        self.waves[1:] = self.waves[:-1]
        self.shapes[0] = abs(self.bend)
        self.waves[0] = x

    def save(self):
        return {k: getattr(self, k).tolist() for k in ("rest", "bend", "waves", "shapes")}

    def restore(self, state):
        if state.keys() != self.save().keys():
            raise ValueError("incomplete material state")
        pending = {}
        for k, v in state.items():
            a = np.array(v, float)
            limit = .35 if k == "rest" else 1
            if a.shape != getattr(self, k).shape or not np.all(abs(a) <= limit) or (k == "shapes" and a.min() < 0):
                raise ValueError(k)
            pending[k] = a
        vars(self).update(pending)
