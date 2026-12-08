"""Water for the water creatures (owner 2026-12-08: "Let's make water creatures? Fish, crabs, octopi"). Hand-written physics, no training.

Drag-only water (resistive force theory, the textbook model of eels and worms in thick water): every body piece feels a drag against its
own velocity, CN per metre across the piece and CT along it, with CT < CN. There is no inertia: each tick the body takes the velocity
(U, V, turn rate) at which the drag forces and their turning moments add up to zero. So a body that only bends cannot drift; a travelling
bend wave pushes it forward, because the sideways drag of the pieces has a backward component. The same solver serves every body: a head
(an ellipse, drawn as a few pieces) with any number of chains of pieces hung on it at anchors (a fish has one chain, an octopus eight).

A BODY: head pieces in the head frame (fixed) + chains. Chain c has an anchor (x, y) on the head, a base direction, NSEG pieces of length L,
and one bend per joint (radians, relative to the piece before; joint 0 bends the first piece against the base direction). Bends are set
by the brain each tick (kinematic muscles: the body takes the shape at once), clipped to +-BMAX.
  step(bends) moves the body by DT and returns the head's world speed.
Numpy only. World: same disc as bug/bug.py (20 m, 10 food, eaten within 1.5 m of the head's nose, 60 s); a tick is 0.02 s as crawl.DT."""
import numpy as np
DT, CN, CT, BMAX = 0.02, 1.0, 0.35, 1.0
R_ARENA, NFOOD, EAT, SECS = 20.0, 10, 1.5, 60.0


def new_food(rng, n): r = R_ARENA * np.sqrt(rng.random(n)); a = rng.uniform(0, 2 * np.pi, n); return np.stack([r * np.cos(a), r * np.sin(a)], 1)


class Body:
    def __init__(self, chains, head_len=0.5, head_w=0.25, head_cn=1.0, fin=None):
        """chains: list of dict(anchor=(x, y), dir=angle, n=pieces, L=length); fin: optional per-chain list of drag multipliers per piece
        (a tail fin = a last piece with more sideways drag)"""
        self.chains = chains; self.nj = [c['n'] for c in chains]
        hx = np.linspace(head_len / 2, -head_len / 2, 3); self.head = [(np.array([x, 0.0]), np.array([1.0, 0.0]), head_len / 3, head_cn * (1 + 2 * head_w)) for x in hx]
        self.fin = fin or [np.ones(c['n']) for c in chains]; self.nose = np.array([head_len / 2, 0.0])
        self.reset()

    def reset(self, x=0.0, y=0.0, th=0.0):
        self.x, self.y, self.th = x, y, th; self.bends = [np.zeros(n) for n in self.nj]; self.prev = self.shape(); self.dist = 0.0

    def shape(self, bends=None):
        """pieces in the head frame: list of (centre, unit tangent, length, drag multiplier)"""
        bends = self.bends if bends is None else bends; out = list(self.head)
        for c, b, f in zip(self.chains, bends, self.fin):
            p = np.array(c['anchor'], float); a = c['dir']
            for k in range(c['n']):
                a = a + b[k]; t = np.array([np.cos(a), np.sin(a)]); out.append((p + t * c['L'] / 2, t, c['L'], f[k] * CN)); p = p + t * c['L']
        return out

    def points(self):
        """world positions of every chain's joints, for drawing: list of arrays [n + 1, 2]"""
        R = self._R(); res = []
        for c, b in zip(self.chains, self.bends):
            p = np.array(c['anchor'], float); a = c['dir']; pts = [p.copy()]
            for k in range(c['n']): a = a + b[k]; p = p + c['L'] * np.array([np.cos(a), np.sin(a)]); pts.append(p.copy())
            res.append(np.array(pts) @ R.T + [self.x, self.y])
        return res

    def _R(self): c, s = np.cos(self.th), np.sin(self.th); return np.array([[c, -s], [s, c]])

    def step(self, bends):
        self.bends = [np.clip(np.asarray(b, float), -BMAX, BMAX) for b in bends]; new = self.shape()
        # in the head frame: piece velocity = (U, V) + W x r + shape velocity w; force = -L (CT (v.t) t + cn (v.n) n). Solve sum F = 0, sum torque = 0.
        A = np.zeros((3, 3)); b = np.zeros(3)
        for (p0, _, _, _), (p, t, L, cn) in zip(self.prev, new):
            w = (p - p0) / DT; D = L * (CT * np.outer(t, t) + cn * (np.eye(2) - np.outer(t, t)))
            J = np.array([[1.0, 0.0, -p[1]], [0.0, 1.0, p[0]]])           # velocity of the piece per unit (U, V, W)
            F_lin = D @ J; F_w = D @ w                                   # force = -(F_lin x + F_w)
            A[:2] += F_lin; b[:2] -= F_w; A[2] += p[0] * F_lin[1] - p[1] * F_lin[0]; b[2] -= p[0] * F_w[1] - p[1] * F_w[0]
        U, V, W = np.linalg.solve(A, b); self.prev = new
        R = self._R(); v = R @ np.array([U, V]); self.x += v[0] * DT; self.y += v[1] * DT; self.th += W * DT; self.dist += np.hypot(*v) * DT
        return v, W

    def nose_world(self): return self._R() @ self.nose + [self.x, self.y]


def fish(n=8, L=0.25, tail_fin=3.0):
    """a fish: head 0.5 m, one chain of n pieces straight back; the last piece is the tail fin (more sideways drag)"""
    fin = np.ones(n); fin[-1] = tail_fin
    return Body([dict(anchor=(-0.25, 0.0), dir=np.pi, n=n, L=L)], fin=[fin])


def octopus(arms=8, n=6, L=0.2, spread=0.9, head_len=0.6):
    """an octopus seen from above, swimming head first: arms hang back from the rear of the head in a fan of +-spread rad"""
    ang = np.linspace(-spread, spread, arms); ch = []
    for a in ang: ch.append(dict(anchor=(-head_len / 2 + 0.05 * np.cos(a), 0.12 * np.sin(a)), dir=np.pi + a, n=n, L=L))
    return Body(ch, head_len=head_len, head_w=0.35)


def hand_wave(t, n, period=16, amp=0.5, lag=1):
    """the hand twin: bend of joint k = amp sin(2 pi (t - lag k) / period), a wave running tail-ward at lag ticks per piece"""
    return amp * np.sin(2 * np.pi * (t - lag * np.arange(n)) / period)
