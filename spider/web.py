"""Spider that builds an orb web (thread 2026-12-08 "Build a spider that spins webs"; design in spider/PLAN.md).
Top view, kinematic body (heading th, speed v, steer s > 0 = turn left). The web is the spider's own path while it spins.
Three behaviours, run by a hand-written sequencer (the only new hand part besides the sensors):
  RADII   at the hub a hand rule picks the middle of the widest gap between the radii laid so far and puts a light far out that way;
          the shelf's eye (bearing ring, mirror-paired) + steer parts (library/vision.py Seer) walk the spider to it, out to the frame.
          (A first version let the eye see 'emptiness' per column directly; with two equal gaps the arrow points between them, onto the
          radius already there: 29-63 radii, bundled. LOG 2026-12-08 23:39.)
          At the frame it attaches, turns round (reflex) and walks home to the hub with the same Seer, now seeing the hub as a light.
          Stops when the widest gap is under GAPMAX.
  Threads are taut: a radius is straight from hub to frame, the spiral is glued where the walk crosses a radius, straight in between.
  SPIRAL  from the frame, hub on the left, the spider keeps a fixed spacing from the last thread on its RIGHT (the frame on the first lap,
          then the turn before): two right feelers (side, front-right) ray-cast against frame and spiral threads. The KEEP part (a new
          shelf cell, library/school.py JOB=keep) or its hand teacher turns feels into steer. Stops at the free zone round the hub.
  python spider/web.py [frame seed] -> spider/results/web_hand_<seed>.png (teacher keeper)"""
import os, sys, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
if LIB not in sys.path: sys.path.insert(0, LIB)
V0, TURN, N_EYE = 0.06, 0.10, 12                 # speed (m per tick), turn rate at |s| = 1 (rad per tick), eye columns
D0, LMAX = 0.45, 1.2                             # spiral spacing wanted (m), feeler length (m)
FEEL_ANG = np.deg2rad([-90.0, -40.0])            # side and front-right feelers
KA, KD = 1.5, 1.5
SETTLE = 25
GAPMAX, HUB_FREE, SEE = np.deg2rad(36.0), 1.3, 15.0


def frame(seed, n=None):
    """a convex frame: n anchors (5-7) at radius 4.5-6.5 round the hub, angles jittered"""
    rng = np.random.default_rng(seed); n = n or int(rng.integers(5, 8)); a = np.sort(2 * np.pi * (np.arange(n) + rng.uniform(-0.25, 0.25, n)) / n + rng.uniform(0, 2 * np.pi))
    r = rng.uniform(4.5, 6.5, n); P = np.stack([r * np.cos(a), r * np.sin(a)], 1); return np.concatenate([P, P[:1]])


def ray(p, ang, segs, L):
    """distance along the ray from p at angle ang to the nearest segment in segs [n, 4], or L if none within L"""
    if len(segs) == 0: return L
    d = np.array([math.cos(ang), math.sin(ang)]); a, b = segs[:, :2], segs[:, 2:]; e = b - a; w = a - p
    den = d[0] * e[:, 1] - d[1] * e[:, 0]; ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1.0)
    t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den; u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
    hit = ok & (t > 0) & (u >= 0) & (u <= 1); return float(min(L, t[hit].min())) if hit.any() else L


def feels(p, th, segs):
    """feeler touch: 1 - d / LMAX per feeler (0 = nothing within reach)"""
    return np.array([1 - ray(p, th + a, segs, LMAX) / LMAX for a in FEEL_ANG])


def keep_teacher(f):
    """hand rule (the bar for the KEEP school). The two feelers touch the outer thread at P1 (side) and P2 (front-right); the line through
    them gives the thread's slant a (> 0: it bends toward the spider, ahead) and its distance d. Steer = KA a + KD (D0 - d) / D0, so the spider
    lies parallel to the thread at spacing D0. Nothing on the side feeler: turn right (toward where the thread should be).
    f [..., 2] (side, front) -> steer in [-1, 1], s > 0 = left (away from the outer thread)"""
    f = np.asarray(f, dtype=float); d1 = (1 - f[..., 0]) * LMAX; d2 = (1 - f[..., 1]) * LMAX
    x1, y1 = d1 * math.cos(FEEL_ANG[0]), d1 * math.sin(FEEL_ANG[0]); x2, y2 = d2 * math.cos(FEEL_ANG[1]), d2 * math.sin(FEEL_ANG[1])
    wx, wy = x2 - x1, y2 - y1; a = np.arctan2(wy, wx); d = np.abs(x1 * wy - y1 * wx) / np.maximum(1e-9, np.hypot(wx, wy))
    v = KA * a + KD * (D0 - d) / D0
    return np.clip(np.where(f[..., 0] <= 0, -0.5, v), -1, 1)


def beacon_eye(p, th, b, N=None):
    """the shelf eye's input for one light at world point b (vision.ring_eyes, columns about one column wide), at full brightness
    whatever its distance (the light is a direction, not a thing)"""
    N = N or N_EYE; d = b - p; ang = math.atan2(d[1], d[0]) - th; ph = 2 * np.pi * np.arange(N) / N; acc = 0.5 * 2 * np.pi / N
    dd = np.remainder(ph - ang + np.pi, 2 * np.pi) - np.pi; return 0.8 * np.exp(-dd ** 2 / (2 * acc ** 2))


def hub_eye(p, th, N=N_EYE):
    import vision as VI
    return VI.ring_eyes(p, th, np.zeros((1, 2)), N)


def inside(p, F):
    """signed distance-ish: True while p is inside the frame polygon (convex, counter-clockwise)"""
    a, b = F[:-1], F[1:]; e = b - a; w = p - a; return bool(np.all(e[:, 0] * w[:, 1] - e[:, 1] * w[:, 0] > 0))


class Spider:
    def __init__(self, F, steer_radii, steer_keep, rng=None, max_ticks=20000):
        """steer_radii(eye) -> s (a Seer, reset per leg of the trip); steer_keep(feels) -> s"""
        self.F, self.sr, self.sk = F, steer_radii, steer_keep; self.rng = rng or np.random.default_rng(0); self.max = max_ticks
        self.p = np.zeros(2); self.th = float(self.rng.uniform(0, 2 * np.pi)); self.radii, self.dirs, self.spiral, self.rsegs, self.anch, self.anch_r = [], [], [], [], [], []
        self.mode = 'out'; self.cur = [self.p.copy()]; self.t = 0; self.goal = None; self.track = []; self.frame_segs = np.concatenate([F[:-1], F[1:]], 1)

    def move(self, s):
        s = float(np.clip(s, -1, 1)); self.th += TURN * s; v = V0 * (1 - 0.7 * abs(s))
        self.p = self.p + v * np.array([math.cos(self.th), math.sin(self.th)]); self.t += 1

    def run(self, record=False):
        F = self.F; seer = self.sr()
        while self.t < self.max:
            if self.mode == 'out':                                  # walk out toward the widest gap (as seen from the hub)
                if self.goal is None: self.goal = self.pick_gap()
                s = seer.step(beacon_eye(self.p, self.th, self.goal))
                self.move(s); self.cur.append(self.p.copy())
                if not inside(self.p, F):
                    self.radii.append(np.array(self.cur)); self.rsegs.append(np.concatenate([np.zeros(2), self.p])); self.dirs.append(math.atan2(self.p[1], self.p[0])); self.th += math.pi; self.mode = 'home'; seer = self.sr(); self.goal = None
            elif self.mode == 'home':
                self.move(seer.step(hub_eye(self.p, self.th)))
                if np.hypot(*self.p) < 0.15:
                    seer = self.sr(); self.cur = [self.p.copy()]
                    if self.widest_gap() < GAPMAX: self.mode = 'toframe'
                    else: self.mode = 'out'
            elif self.mode == 'toframe':                            # last trip out along the widest gap, then turn left: the spiral starts at the frame
                if self.goal is None: self.goal = self.pick_gap()
                self.move(seer.step(beacon_eye(self.p, self.th, self.goal)))
                if np.hypot(*self.p) > 0.0 and ray(self.p, self.th, self.frame_segs, 10) < D0:
                    self.th += math.pi / 2; self.t_spiral = self.t; self.mode = 'spiral'; self.anch.append(self.foot()); self.anch_r.append(-1); self.cur = [self.p.copy()]; self.keep = self.sk()
            elif self.mode == 'spiral':
                segs = self.thread_segs(); f = feels(self.p, self.th, segs); s = self.keep(f); q = self.p.copy(); self.move(s); self.cur.append(self.p.copy())
                if self.t - self.t_spiral > SETTLE: self.attach(q, self.p)          # glue once the turn onto the spiral has settled
                if record: self.track.append((self.t, f.tolist(), float(s)))
                if np.hypot(*self.p) < HUB_FREE or not inside(self.p, F): self.spiral = np.array(self.cur); self.mode = 'done'; break
        if self.mode == 'spiral': self.spiral = np.array(self.cur)
        return self

    def pick_gap(self):
        """hand rule (the next school to replace): the middle of the widest gap between radii, ties to the one most ahead; the first radius
        goes where the spider faces. Returned as a world point on the gap's line, 30 m out (beyond any frame): the light the eye then steers to"""
        if not self.dirs: g = self.th
        else:
            a = np.sort(np.remainder(self.dirs, 2 * np.pi)); w = np.diff(np.concatenate([a, a[:1] + 2 * np.pi])); c = a + w / 2
            ahead = np.cos(c - self.th); i = int(np.argmax(w + 1e-3 * ahead)); g = c[i]
        return 30.0 * np.array([math.cos(g), math.sin(g)])

    def widest_gap(self):
        a = np.sort(np.remainder(self.dirs, 2 * np.pi)); return float(np.max(np.diff(np.concatenate([a, a[:1] + 2 * np.pi]))))

    def foot(self):
        """the spiral thread starts glued to the frame, at the point nearest the spider"""
        a, b = self.frame_segs[:, :2], self.frame_segs[:, 2:]; e = b - a; u = np.clip(((self.p - a) * e).sum(1) / (e * e).sum(1), 0, 1)
        q = a + u[:, None] * e; return q[int(np.argmin(np.hypot(*(q - self.p).T)))]

    def attach(self, q, p):
        """where the step q -> p crosses a radius, the spiral thread is glued to it: the taut spiral is the chain of these anchors"""
        R = np.array(self.rsegs); a, b = R[:, :2], R[:, 2:]; e = b - a; d = p - q
        den = d[0] * e[:, 1] - d[1] * e[:, 0]; ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1.0); w = a - q
        t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den; u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
        for i in np.where(ok & (t >= 0) & (t < 1) & (u >= 0) & (u <= 1))[0]:
            if self.anch_r and self.anch_r[-1] == i: continue           # a wobble across the same radius twice: one glue point
            self.anch.append(q + t[i] * d); self.anch_r.append(int(i))

    def thread_segs(self, skip=2):
        """what the feelers can touch: the frame and the taut spiral up to SKIP glue points back (radii feel different and are ignored)"""
        c = np.array(self.anch[:-skip]) if len(self.anch) > skip + 1 else np.zeros((0, 2))
        sp = np.concatenate([c[:-1], c[1:]], 1) if len(c) > 1 else np.zeros((0, 4)); return np.concatenate([self.frame_segs, sp])


def measure(sp):
    """web quality: radii count and gap evenness; spiral laps, spacing between turns along rays from the hub, crossings"""
    out = dict(radii=len(sp.radii), done=sp.mode == 'done', ticks=sp.t)
    if sp.dirs:
        a = np.sort(np.remainder(sp.dirs, 2 * np.pi)); g = np.diff(np.concatenate([a, a[:1] + 2 * np.pi])); out.update(gap_max_deg=float(np.rad2deg(g.max())), gap_cv=float(g.std() / g.mean()))
    A = np.array(sp.anch); out['glue_points'] = len(A)
    if len(A) > 4:
        ang = np.unwrap(np.arctan2(A[:, 1], A[:, 0])); out['laps'] = float((ang[-1] - ang[0]) / (2 * np.pi)); g = []
        for i in range(len(sp.rsegs)):                                    # spacing: distance between successive glue points on each radius
            r = np.array([np.hypot(*A[k]) for k in range(len(A)) if sp.anch_r[k] == i])
            if len(r) > 1: g += list(-np.diff(r))
        if g: g = np.array(g); out.update(spacing_mean=float(g.mean()), spacing_cv=float(g.std() / max(1e-9, abs(g.mean()))), spacing_min=float(g.min()), spacing_max=float(g.max()))
        out['crossings'] = crossings(A, skip=2)
    return out


def crossings(S, skip=12):
    segs = np.concatenate([S[:-1], S[1:]], 1); n = 0
    for i in range(0, len(segs), 3):
        a, b = segs[i, :2], segs[i, 2:]; o = segs[i + skip:]
        if len(o) == 0: break
        def side(p, q, r): return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
        d1 = side(a, b, o[:, :2]); d2 = side(a, b, o[:, 2:]); d3 = side(o[:, :2], o[:, 2:], a); d4 = side(o[:, :2], o[:, 2:], b)
        n += int(np.sum((d1 * d2 < 0) & (d3 * d4 < 0)))
    return n


def draw(sp, path, title='', walked=True):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 6), facecolor='#f4ecdf'); ax.set_facecolor('#f4ecdf'); F = sp.F
    ax.plot(F[:, 0], F[:, 1], color='#3b2a1a', lw=1.6)
    S = np.asarray(sp.spiral)
    if len(S) and walked: ax.plot(S[:, 0], S[:, 1], color='#c9a27a', lw=0.5)
    if walked:
        for R in sp.radii: ax.plot(R[:, 0], R[:, 1], color='#c9a27a', lw=0.5)
    for r in sp.rsegs: ax.plot([r[0], r[2]], [r[1], r[3]], color='#3b2a1a', lw=0.9)
    A = np.array(sp.anch)
    if len(A): ax.plot(A[:, 0], A[:, 1], color='#8a4b1c', lw=0.9)
    ax.plot(*sp.p, 'o', color='#1a1a1a', ms=6); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=9)
    fig.savefig(path, dpi=110, bbox_inches='tight'); plt.close(fig)


def seer_factory(bearing='bearing_s1', steer='steer_s1'):
    import vision as VI
    return lambda: VI.Seer(bearing, steer, N_EYE)


def keep_hand(): return lambda f: float(keep_teacher(f))


if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    sp = Spider(frame(seed), seer_factory(), keep_hand, np.random.default_rng(seed)).run()
    m = measure(sp); print(json.dumps(m)); draw(sp, f'{HERE}/results/web_hand_{seed}.png', json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in m.items()}))
