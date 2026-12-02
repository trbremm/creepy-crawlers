"""Legless segmented bodies seen from above: snakes and snails (and worms). Same quasi-static, friction-dominated physics
as crawl.py / milli.py: each step the head frame takes the velocity (forward, sideways, turn) that minimises the friction
dissipation of all segments, given how the body changes its own shape. Numpy only.

Body: a chain of n_seg segments (k = 0 is the head). Joint j between segments j and j+1 bends by b_j in [-BMAX, BMAX].
Each segment touches the ground at its centre. Two modes:
  snake  friction is anisotropic: sliding sideways (normal to the segment) costs MU_N, sliding along it MU_F forwards and
         MU_B backwards (scales). Action per segment: bend velocity of the joint behind it (the tail segment's is unused).
         A snake moves by sending bending waves down its body (lateral undulation).
  snail  isotropic friction whose strength each segment sets itself: g_k in [0, 1] -> MU_LO + (MU_HI - MU_LO) g_k (mucus
         that sticks or glides), and each segment can stretch or shrink its length by e_k in [-EMAX, EMAX]. Action per
         segment: (bend velocity, stretch velocity, grip velocity). A snail (or earthworm) moves by waves of
         contraction along its foot: the gripping parts hold, the gliding parts are pulled or pushed along.
Integration: lever arms at the midpoint shape and an exact rigid-motion update, so a standing wave (no travelling) gives
no net drift (first-order updates made a 20-segment snake drift 80 m on a standing wave).
Sensors per segment (local): bend of the joint behind (/BMAX), stretch (/EMAX), grip, and the segment's own velocity
along and across itself. Body: head-frame velocity. x, y in info = displacement of the centroid of the segment centres.
step(action (n_seg, 3)) -> (seg (n_seg, 5), body (3,), info). Unused action columns are ignored."""
import numpy as np
from crawl import DT

SEG, BMAX, VB, EMAX, VE, VG = 0.5, 0.6, 3.0, 0.3, 2.0, 5.0
MU_N, MU_F, MU_B = 10.0, 1.0, 1.5          # snake: sideways, forwards, backwards
MU_LO, MU_HI = 0.05, 1.0                  # snail: gliding, gripping


def se2_step(pos, th, v, dt):
    """Move a frame by the constant body twist v = (vx, vy, om) for dt, exactly (no first-order drift on fast turns)."""
    w = v[2] * dt
    if abs(w) < 1e-9: s, c1 = 1.0, 0.0
    else: s, c1 = np.sin(w) / w, (1 - np.cos(w)) / w
    dx, dy = dt * (s * v[0] - c1 * v[1]), dt * (c1 * v[0] + s * v[1]); cs, sn = np.cos(th), np.sin(th)
    return pos + np.array([cs * dx - sn * dy, sn * dx + cs * dy]), th + w


class Worm:
    def __init__(self, n_seg=12, mode='snake'):
        assert mode in ('snake', 'snail'); self.ns, self.mode = n_seg, mode; self.reset()

    def reset(self, seed=None):
        rng = np.random.default_rng(seed); ns = self.ns; self.pos = np.zeros(2); self.th = 0.0; self.t = 0
        self.b = rng.uniform(-0.05, 0.05, ns - 1) if seed is not None else np.zeros(ns - 1)
        self.e = np.zeros(ns); self.g = np.full(ns, 0.5) if self.mode == 'snail' else np.ones(ns)
        self.c0 = self.centroid(); self.vs = np.zeros((ns, 2))
        return self._obs(np.zeros(3))

    def shape(self, b=None, e=None):
        """Segment centres (ns, 2) and headings (ns,) in the head frame."""
        b = self.b if b is None else b; e = self.e if e is None else e
        psi = np.concatenate([[0.0], np.cumsum(b)]); d = np.stack([np.cos(psi), np.sin(psi)], 1); L = SEG * (1 + e)
        c = np.zeros((self.ns, 2)); c[1:] = -np.cumsum(L[:-1, None] / 2 * d[:-1] + L[1:, None] / 2 * d[1:], 0)
        return c, psi

    def centroid(self):
        c, _ = self.shape(); m = c.mean(0); cs, sn = np.cos(self.th), np.sin(self.th)
        return self.pos + np.array([cs * m[0] - sn * m[1], sn * m[0] + cs * m[1]])

    def _obs(self, v):
        bb = np.concatenate([self.b, [0.0]]) / BMAX
        return np.stack([bb, self.e / EMAX, self.g, self.vs[:, 0], self.vs[:, 1]], 1), np.asarray(v, float)

    def _metric(self, psi, vt_sign):
        """Per-segment 2x2 friction weights in the head frame."""
        t = np.stack([np.cos(psi), np.sin(psi)], 1); nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        if self.mode == 'snake':
            mt = np.where(vt_sign < 0, MU_B, MU_F); mn = np.full(self.ns, MU_N)
        else:
            mt = mn = MU_LO + (MU_HI - MU_LO) * self.g
        return mt[:, None, None] * t[:, :, None] * t[:, None, :] + mn[:, None, None] * nrm[:, :, None] * nrm[:, None, :]

    def step(self, action):
        act = np.clip(np.asarray(action, float).reshape(self.ns, 3), -1, 1)
        b2 = np.clip(self.b + VB * act[:-1, 0] * DT, -BMAX, BMAX)
        e2 = np.clip(self.e + VE * act[:, 1] * DT, -EMAX, EMAX) if self.mode == 'snail' else self.e
        c1, _ = self.shape(); c2, _ = self.shape(b2, e2); uc = (c2 - c1) / DT
        c, psi = self.shape((self.b + b2) / 2, (self.e + e2) / 2)               # lever arms and headings at the midpoint shape
        Jp = np.stack([-c[:, 1], c[:, 0]], 1); G = np.zeros((self.ns, 2, 3)); G[:, 0, 0] = G[:, 1, 1] = 1; G[:, :, 2] = Jp
        sgn = np.ones(self.ns)
        for _ in range(2):                                   # forward/backward friction differ: solve, re-pick the side, solve again
            M = self._metric(psi, sgn); A = np.einsum('kia,kij,kjb->ab', G, M, G) + 1e-6 * np.eye(3); bb = -np.einsum('kia,kij,kj->a', G, M, uc)
            v = np.linalg.solve(A, bb); vel = v[:2] + v[2] * Jp + uc
            sgn = (vel * np.stack([np.cos(psi), np.sin(psi)], 1)).sum(1)
            if self.mode != 'snake': break
        t = np.stack([np.cos(psi), np.sin(psi)], 1); self.vs = np.stack([(vel * t).sum(1), vel[:, 0] * -t[:, 1] + vel[:, 1] * t[:, 0]], 1)
        self.pos, self.th = se2_step(self.pos, self.th, v, DT)
        self.b, self.e = b2, e2
        if self.mode == 'snail': self.g = np.clip(self.g + VG * act[:, 2] * DT, 0, 1)
        seg, body = self._obs(v); cen = self.centroid() - self.c0
        return seg, body, dict(x=cen[0], y=cen[1], heading=self.th + 0.0, effort=float((act ** 2).mean()))


def hand_snake(env, amp=0.5, freq=1.0, lag=2 * np.pi / 8, steps=500, seed=0):
    """Serpenoid gait: joint j follows amp sin(2 pi f t - j lag) (a wave from head to tail when lag > 0)."""
    env.reset(seed); j = np.arange(env.ns - 1)
    for t in range(steps):
        tb = amp * np.sin(2 * np.pi * freq * t * DT - lag * j); a = np.zeros((env.ns, 3)); a[:-1, 0] = (tb - env.b) / (VB * DT)
        *_, info = env.step(a)
    return info['x'], info['y'], info['heading']


def hand_snail(env, freq=1.0, lag=2 * np.pi / 6, steps=500, seed=0, grip_on_short=True):
    """Peristaltic wave: segment k stretches as sin(2 pi f t - k lag) and grips while it is short (or while long)."""
    env.reset(seed); k = np.arange(env.ns)
    for t in range(steps):
        s = np.sin(2 * np.pi * freq * t * DT - lag * k); te = EMAX * s; tg = ((s < 0) if grip_on_short else (s > 0)).astype(float)
        a = np.zeros((env.ns, 3)); a[:, 1] = (te - env.e) / (VE * DT); a[:, 2] = (tg - env.g) / (VG * DT)
        *_, info = env.step(a)
    return info['x'], info['y'], info['heading']


if __name__ == '__main__':
    for ns in (8, 12, 20):
        e = Worm(ns, 'snake')
        for lag in (2 * np.pi / 4, 2 * np.pi / 8, 2 * np.pi / ns, -2 * np.pi / 8, 0.0):
            x, y, h = hand_snake(e, lag=lag); print(f'snake {ns:2d} seg, lag {lag:+.2f} rad/joint: x {x:6.2f} m  y {y:5.2f}  heading {h:5.2f}')
    for ns in (8, 12, 20):
        e = Worm(ns, 'snail')
        for lag in (2 * np.pi / 6, -2 * np.pi / 6, 0.0):
            for gs in (True, False):
                x, y, h = hand_snail(e, lag=lag, grip_on_short=gs)
                print(f'snail {ns:2d} seg, lag {lag:+.2f} rad/seg, grip while {"short" if gs else "long "}: x {x:6.2f} m  y {y:5.2f}  heading {h:5.2f}')
