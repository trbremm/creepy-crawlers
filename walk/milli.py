"""A segmented crawler (millipede) seen from above. Extends crawl.py without changing it: same leg geometry, same joints,
same friction-dominated quasi-static physics, but the body is a chain of n_seg segments joined by bending joints.

Body: segment k (k = 0 is the head) carries one leg pair: leg 2k (left) and leg 2k+1 (right), the same numbering as
crawl.Crawler, so "the leg in front / behind on the same side" is still i - 2 / i + 2.
Joint j (j = 0 .. n_seg-2) joins segment j to segment j+1; its bend angle b_j in [-BMAX, BMAX] (b > 0 = the rear turns left).
Action: (n_legs, 2) leg velocities in [-1, 1] as in crawl.py, plus (n_seg-1,) bend velocities in [-1, 1] (scaled by VB).
Physics: the body shape is fully set by the joints; each step the head frame takes the velocity (forward, sideways, turn) that
makes the gripping feet slip least (weighted least squares), as in crawl.py. Foot and segment velocities caused by the
joints (legs and bending) are included, so bending alone can move the body.
Support differs from crawl.py, which tests whether the one body centre lies inside the polygon of gripping feet. Here each
segment is held up if, among the legs of that segment and its two neighbours, at least one left and one right foot grip.
An unsupported segment drags its belly at its own centre (weight BELLY_SEG x its belly area / the default 0.8 x 0.6), so a sagging segment also resists turning.
Integration (v2, 2026-12-01 ~16:50): lever arms at the midpoint shape and an exact rigid-motion update. The first version
(first-order update) was badly off whenever the body bends: hand gait + bending wave on 10 segments gave 5.4 m at dt 0.02
and 22.0 m at dt 0.005. Runs made with the first version: results/milli_*_{1,2,3}.json from 15:00–15:40.
x, y in info are the displacement of the centroid of the segment centres since reset.
Support reach (env.reach = metres, default None = the original rule: own and the two neighbouring segments): a segment
is held up if a left and a right foot grip on segments whose centres lie within `reach` along the body. reach 1.7 = about
two segments each way on the default body; lets legs carry a legless abdomen and bridge a gap.
World (env.world = world.World(...)): posts block segment centres (one-sided contact solved in the same least squares,
sliding along the post allowed; env.touch = per-segment contact), feet on a post or over a gap cannot grip, segments over
a gap have no belly drag, and a segment over a gap that is not held up makes the body fall in (env.fallen; it stops).
Body shapes (set_shape): each segment can have its own length, width and leg length, and can be legless.
Per-leg sensors (local): swing, lift, grip, own segment's belly. Per-joint sensor: bend. Body: forward, sideways, turn rate
of the head frame, share of segments on the belly.
step(leg_action, bend_action) -> (leg (n, 3), seg_belly (n_seg,), bend (n_seg-1,), body (4,), info)."""
import numpy as np
from crawl import DT, AMAX, VA, VH, LEG

SEG, WIDTH, BMAX, VB, BELLY_SEG = 0.8, 0.6, 0.5, 3.0, 10.0
FALL_T = 0.04          # seconds a segment may hang unsupported over a gap before the body falls in (2 steps)


def se2_step(pos, th, v, dt):
    """Move a frame by the constant body twist v = (vx, vy, om) for dt, exactly."""
    w = v[2] * dt
    if abs(w) < 1e-9: s, c1 = 1.0, 0.0
    else: s, c1 = np.sin(w) / w, (1 - np.cos(w)) / w
    dx, dy = dt * (s * v[0] - c1 * v[1]), dt * (c1 * v[0] + s * v[1]); cs, sn = np.cos(th), np.sin(th)
    return pos + np.array([cs * dx - sn * dy, sn * dx + cs * dy]), th + w


class Millipede:
    def __init__(self, n_seg=10, seg=SEG, width=WIDTH):
        self.ns = n_seg; self.n = n = 2 * n_seg; self.seg, self.width = seg, width
        self.set_shape()
        self.side = np.where(np.arange(n) % 2 == 0, 1.0, -1.0); self.sg = np.arange(n) // 2
        self.stiff = False; self.world = None; self.reach = None; self.reset()

    def set_shape(self, seg_len=None, width=None, leg_len=None, legs=None):
        """Per-segment body shape (arrays of n_seg; None = uniform defaults): segment length, body width, leg length, and
        whether the segment has legs (a legless segment's legs are marked dead; it rests on its neighbours or drags)."""
        ns = self.ns; f = lambda x, d: np.full(ns, d, float) if x is None else np.asarray(x, float)
        self.L, self.W, self.LL = f(seg_len, self.seg), f(width, self.width), f(leg_len, LEG)
        self.haslegs = np.ones(ns, bool) if legs is None else np.asarray(legs, bool)
        self.alive = np.repeat(self.haslegs, 2).copy()

    def reset(self, seed=None):
        rng = np.random.default_rng(seed); self.pos = np.zeros(2); self.th = 0.0; self.t = 0
        self.a = rng.uniform(-0.1, 0.1, self.n) if seed is not None else np.zeros(self.n); self.h = np.zeros(self.n); self.b = np.zeros(self.ns - 1)
        self.c0 = self.centroid(); self.gm = np.ones(self.n); self.fallen = False; self.hang = np.zeros(self.ns, int); self.touch = np.zeros(self.ns)
        return self._obs(np.zeros(3), np.zeros(self.ns, bool))

    def shape(self, b=None):
        """Segment centres (ns, 2) and headings (ns,) in the head frame."""
        b = self.b if b is None else b; psi = np.concatenate([[0.0], np.cumsum(b)]); d = np.stack([np.cos(psi), np.sin(psi)], 1)
        c = np.zeros((self.ns, 2)); c[1:] = -np.cumsum(self.L[:-1, None] / 2 * d[:-1] + self.L[1:, None] / 2 * d[1:], 0)
        return c, psi

    def feet(self, a=None, b=None):
        """Foot positions in the head frame, (n, 2)."""
        a = self.a if a is None else a; c, psi = self.shape(b); ps = psi[self.sg]
        ll, ww = self.LL[self.sg], self.W[self.sg]; loc = np.stack([ll * np.sin(a), self.side * (ww / 2 + ll * np.cos(a))], 1)          # in the segment frame
        cs, sn = np.cos(ps), np.sin(ps)
        return c[self.sg] + np.stack([cs * loc[:, 0] - sn * loc[:, 1], sn * loc[:, 0] + cs * loc[:, 1]], 1)

    def grip(self, h=None):
        h = self.h if h is None else h
        return np.clip((0.5 - h) / 0.2, 0, 1) * self.alive * self.gm                        # gm: ground under the foot (world.py)

    def to_world(self, p):
        cs, sn = np.cos(self.th), np.sin(self.th); return self.pos + p @ np.array([[cs, sn], [-sn, cs]])

    def support(self, w):
        g = w > 0.5; L = np.zeros(self.ns, bool); R = np.zeros(self.ns, bool)
        np.logical_or.at(L, self.sg[0::2], g[0::2]); np.logical_or.at(R, self.sg[1::2], g[1::2])
        if self.reach is not None:                                                              # reach model: legs within `reach` metres
            s = np.concatenate([[0.0], np.cumsum((self.L[:-1] + self.L[1:]) / 2)])              # along the body hold the segment up
            near = np.abs(s[:, None] - s[None, :]) <= self.reach
            return (near & L[None]).any(1) & (near & R[None]).any(1)
        def win(x): y = x.copy(); y[1:] |= x[:-1]; y[:-1] |= x[1:]; return y
        return win(L) & win(R)                                                                           # True = held up

    def _obs(self, v, belly):
        leg = np.stack([self.a / AMAX, self.h * 2 - 1, self.grip(), belly[self.sg].astype(float)], 1)
        return leg, belly.astype(float), self.b / BMAX, np.array([v[0], v[1], v[2], belly.mean()])

    def centroid(self):
        c, _ = self.shape(); m = c.mean(0); cs, sn = np.cos(self.th), np.sin(self.th)
        return self.pos + np.array([cs * m[0] - sn * m[1], sn * m[0] + cs * m[1]])

    def step(self, leg_action, bend_action=None):
        act = np.clip(np.asarray(leg_action, float).reshape(self.n, 2), -1, 1)
        bact = np.zeros(self.ns - 1) if (bend_action is None or self.stiff) else np.clip(np.asarray(bend_action, float), -1, 1)
        a2 = np.clip(self.a + VA * act[:, 0] * DT, -AMAX, AMAX); h2 = np.clip(self.h + VH * act[:, 1] * DT, 0, 1)
        b2 = np.clip(self.b + VB * bact * DT, -BMAX, BMAX)
        wd = self.world if (self.world is not None and not self.world.empty()) else None
        if self.fallen: act = act * 0; bact = bact * 0; a2, h2, b2 = self.a, self.h, self.b
        if wd is not None: self.gm = wd.ground(self.to_world(self.feet())).astype(float)
        u = (self.feet(a2, b2) - self.feet()) / DT; w = self.grip()                                      # foot velocity relative to the head frame
        uc = (self.shape(b2)[0] - self.shape()[0]) / DT
        p = self.feet((self.a + a2) / 2, (self.b + b2) / 2); c, _ = self.shape((self.b + b2) / 2)          # lever arms at the midpoint shape
        belly = ~self.support(w); wb = BELLY_SEG * belly * self.L * self.W / (SEG * WIDTH)      # drag scales with the segment's belly area
        if wd is not None:
            sgr = wd.ground(self.to_world(c)); wb = wb * sgr                                    # no ground under a segment: nothing to drag on
            hang = belly & ~sgr; self.hang = np.where(hang, self.hang + 1, 0)                 # an unsupported segment over a gap sags;
            if (self.hang * DT > FALL_T).any(): self.fallen = True                             # held for FALL_T seconds, the body falls in
        if self.fallen: wb = np.full(self.ns, 1e6)
        P = np.concatenate([p, c]); U = np.concatenate([u, uc]); W = np.concatenate([w, wb])
        # minimise sum_i W_i |v + om * J P_i + U_i|^2 over (vx, vy, om); J P = (-Py, Px)
        Jp = np.stack([-P[:, 1], P[:, 0]], 1); A = np.zeros((3, 3)); bb = np.zeros(3)
        A[0, 0] = A[1, 1] = W.sum(); A[0, 2] = A[2, 0] = (W * Jp[:, 0]).sum(); A[1, 2] = A[2, 1] = (W * Jp[:, 1]).sum(); A[2, 2] = (W * (Jp ** 2).sum(1)).sum()
        bb[:2] = -(W[:, None] * U).sum(0); bb[2] = -(W * (Jp * U).sum(1)).sum()
        v = np.linalg.solve(A + 1e-6 * np.eye(3), bb); cs, sn = np.cos(self.th), np.sin(self.th)
        self.touch = np.zeros(self.ns)
        if wd is not None and len(wd.posts):                                                    # posts: segment centres may not enter them
            c2 = self.shape(b2)[0]; Jc = np.stack([-c[:, 1], c[:, 0]], 1); vc = v[:2] + v[2] * Jc + uc
            nxt = self.to_world(c2 + DT * (vc - uc)) ; depth, nw = wd.contact(nxt)
            hit = depth > 0
            if hit.any():
                nh = nw @ np.array([[cs, -sn], [sn, cs]])                                   # normals in the head frame
                K = 1e4; push = 0.5 * depth / DT
                for i in np.where(hit)[0]:
                    g = np.array([[1, 0, Jc[i, 0]], [0, 1, Jc[i, 1]]]); r = nh[i] @ g
                    A += K * np.outer(r, r); bb += K * r * (push[i] - nh[i] @ uc[i])
                v = np.linalg.solve(A + 1e-6 * np.eye(3), bb); self.touch = np.minimum(depth / 0.1, 1.0) * hit
        slip = float((w * ((v[:2] + v[2] * Jp[:self.n] + u) ** 2).sum(1)).sum())
        self.pos, self.th = se2_step(self.pos, self.th, v, DT)
        self.a, self.h, self.b = a2, h2, b2; self.t += 1
        leg, sb, bend, body = self._obs(v, belly); cen = self.centroid() - self.c0
        return leg, sb, bend, body, dict(x=cen[0], y=cen[1], heading=self.th + 0.0, belly=float(belly.mean()), slip=slip, fallen=self.fallen,
                                         effort=float((act ** 2).mean()))


def hand_gait(env, phase_of_leg, freq=1.5, steps=500, seed=0, bend_amp=0.0, bend_lag=0.0):
    """Hand-written gait for checking the simulator (as crawl.hand_gait), optionally with a bending wave."""
    env.reset(seed); bel = 0; j = np.arange(env.ns - 1)
    for t in range(steps):
        ph = 2 * np.pi * freq * t * DT + phase_of_leg; ta = 0.8 * AMAX * np.cos(ph); th = (np.sin(ph) < 0).astype(float)
        tb = bend_amp * np.sin(2 * np.pi * freq * t * DT - bend_lag * j)
        act = np.stack([(ta - env.a) / (VA * DT), (th - env.h) / (VH * DT)], 1)
        *_, info = env.step(act, (tb - env.b) / (VB * DT)); bel += info['belly']
    return info['x'], info['y'], info['heading'], bel / steps


if __name__ == '__main__':
    for ns in (3, 4, 10, 20):
        e = Millipede(ns); i = np.arange(e.n); pair = i // 2
        gaits = {'alternating (neighbours in antiphase)': np.pi * ((pair + i % 2) % 2), 'all legs together': np.zeros(e.n),
                 'wave, 1 wavelength per body': 2 * np.pi * pair / ns + np.pi * (i % 2),
                 'wave, lag 1/6 cycle per segment': 2 * np.pi * pair / 6 + np.pi * (i % 2),
                 'random phases': np.random.default_rng(1).uniform(0, 2 * np.pi, e.n)}
        for name, ph in gaits.items():
            x, y, th, bel = hand_gait(e, ph); print(f'{ns:2d} segments  {name:38s} x {x:6.2f} m  y {y:5.2f}  heading {th:5.2f} rad  belly down {bel:4.0%}')
    e = Millipede(10); i = np.arange(e.n)
    for amp in (0.2, 0.4):
        x, y, th, bel = hand_gait(e, 2 * np.pi * (i // 2) / 6 + np.pi * (i % 2), bend_amp=amp, bend_lag=2 * np.pi / 6)
        print(f'10 segments, wave 1/6 + bending wave amp {amp}: x {x:6.2f} m  y {y:5.2f}  heading {th:5.2f}  belly down {bel:4.0%}')
