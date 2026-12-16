"""Plastic seams as a dynamical system: closed bounds and predictions, no simulation.

Every seam k holds a sign s_k. Bend b, familiarity f and load L do not depend on s
except through f (which bonds a velocity habituates). Bend and load are linear in
u = 1 - f + rho, so the load any history can produce is bounded by the positive
and negative parts of one impulse response. A seam flips +1 -> -1 at s L >= theta
and back at s L <= -theta (a Schmitt latch on the load).
"""
import json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DT = .1


def board(kind='seams'):
    from mendel import seams, resistance, safe_resistance
    m = dict(seams=seams, resistance=resistance, safe=safe_resistance)[kind]
    return m.grow(m.write())


class Seams:
    def __init__(self, b):
        self.b = b
        bonds = b['bonds']; xyz = np.array(b['geometry']['xyz'])
        self.n = n = len(bonds)
        self.i = np.array([x[0] for x in bonds]); self.j = np.array([x[1] for x in bonds])
        length = np.array([x[2] for x in bonds])
        self.axis = (xyz[self.j]-xyz[self.i])/length[:, None]
        deg = np.bincount(np.r_[self.i, self.j], minlength=len(xyz)).astype(float)
        inc = np.zeros((len(xyz), n)); inc[self.i, np.arange(n)] = 1; inc[self.j, np.arange(n)] = 1
        node = inc/np.maximum(deg, 1)[:, None]   # node mean of bend over its bonds
        self.A = .5*(node[self.i]+node[self.j])   # around_k
        body, mat = b['body'], b['material']
        self.relax = math.exp(-DT/body['recovery'])
        self.mix = 1-math.exp(-DT*mat['diffusion'])
        self.alpha = 1-math.exp(-DT/b['polarity']['tau_s'])
        self.theta = b['polarity']['threshold']
        ex = body['exploration']
        self.c = ex['habituation']*mat['plasticity']; self.R = ex['renewal_s']
        self.drive = body['drive']
        self.P = self.relax*((1-self.mix)*np.eye(n)+self.mix*self.A)
        self.H = self.A-np.eye(n)

    # ---- linear response ---------------------------------------------------
    def kernel(self, steps=600):
        """g[t] maps u at lag t to the load now (b and L start from rest)."""
        n = self.n; g = np.zeros((steps, n, n))
        # impulse in u at lag 0 -> b gets (1-relax) e_j; then free evolution
        bstate = (1-self.relax)*np.eye(n); L = np.zeros((n, n))
        for t in range(steps):
            L = (1-self.alpha)*L+self.alpha*(self.H@bstate)
            g[t] = L
            bstate = self.P@bstate
        return g

    def reach(self, lo, hi, steps=600):
        """Largest and smallest load any history of u in [lo,hi] can produce."""
        g = self.kernel(steps)
        pos = np.clip(g, 0, None).sum(0); neg = np.clip(g, None, 0).sum(0)
        top = pos@hi+neg@lo; bottom = pos@lo+neg@hi
        return top, bottom

    def steady(self, u):
        b = np.linalg.solve(np.eye(self.n)-self.P, (1-self.relax)*u)
        return b, self.H@b

    def fmax(self):
        m = math.tanh(1e9); return self.c*m*self.R/(1+self.c*m*self.R)

    # ---- readout -----------------------------------------------------------
    def heading(self, sign, b):
        v = (np.asarray(sign)[:, None]*self.axis[:, :2]*b[:, None]).sum(0)
        return (-math.degrees(math.atan2(v[1], v[0]))) % 360   # same convention as births.measure


def rho_box(S, b, ports=('ring_memory',), full=False):
    """Bounds of the receptor term per bond under the given ports."""
    lo = np.zeros(S.n); hi = np.zeros(S.n)
    body = b['body']
    names = list(body['ports']) if full else ports
    for name in names:
        sites = body['ports'][name]['sites']
        g = body['whole']['feedback_gain'] if name.startswith('applied_') else body['whole']['afferent_gain']
        lo[sites[0]] += g*.25; hi[sites[0]] += g*.25
        for k in sites[1:]:
            lo[k] -= g; hi[k] += g
    if full:  # ambient light change on the w axis, |change| <= 1
        w = S.axis[:, 2]*body['ambient_light']['coupling']
        lo += np.minimum(-np.abs(w), 0); hi += np.abs(w)
    return lo, hi


def report(kind='seams', full=False):
    b = board(kind); S = Seams(b)
    fm = S.fmax()
    rl, rh = rho_box(S, b, full=full)
    lo = 1-fm+rl; hi = 1+rh               # u = 1 - f + rho
    top, bottom = S.reach(lo, hi)
    # quiet: f = 0, ring sites sit somewhere in their box; take the worst case
    quiet_top, quiet_bottom = S.reach(1+rl, 1+rh)
    return S, dict(kind=kind, full_ports=full, theta=S.theta, fmax=fm,
                   set_reach=top.tolist(), reset_reach=(-bottom).tolist(),
                   quiet_reach=np.maximum(quiet_top, -quiet_bottom).tolist())


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(ROOT))
    for full in (False, True):
        S, r = report('seams', full)
        top = np.array(r['set_reach']); res = np.array(r['reset_reach']); q = np.array(r['quiet_reach'])
        print('full ports' if full else 'ring port only', 'fmax %.3f' % r['fmax'])
        print('  set reach   max %.4f  bonds >= theta: %d' % (top.max(), (top >= S.theta).sum()))
        print('  reset reach max %.4f  bonds >= theta: %d  >= 0.04: %d' % (res.max(), (res >= S.theta).sum(), (res >= .04).sum()))
        print('  quiet reach max %.4f' % q.max())


# ---- mean-field laws ---------------------------------------------------------
def contrast(S):
    """L = M f + offset in steady state. M has rows summing to zero: L_k = d_k (f_k - fbar_k)."""
    K = np.linalg.solve(np.eye(S.n)-S.P, (1-S.relax)*np.eye(S.n))
    return -(S.H@K)


def fam(S, sign, v):
    """Steady familiarity per bond under constant planar velocity v."""
    m = np.maximum(0, np.tanh((np.asarray(sign)[:, None]*S.axis[:, :2]@np.asarray(v))/S.drive))
    x = S.c*m*S.R
    return x/(1+x)


def write_map(S, v, sign=None, M=None, offset=0., theta=None, rounds=200):
    """Schmitt latches at the steady loads, flipped one wave at a time until nothing moves."""
    M = contrast(S) if M is None else M
    theta = S.theta if theta is None else theta
    s = np.ones(S.n) if sign is None else np.array(sign, float)
    for _ in range(rounds):
        L = M@fam(S, s, v)+offset
        hit = s*L >= theta
        if not hit.any():
            return s, L
        # the most loaded latch of each wave goes first; ties go together
        s[hit] *= -1
    return s, L
