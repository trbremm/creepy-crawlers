"""Obstacles and gaps for the top-down crawlers (milli.py, worm.py). A World holds
  posts  circles (x, y, r) the body cannot enter (segment centres are discs of radius BODY_R), and on which feet cannot grip;
  gaps   axis-aligned rectangles (x0, y0, x1, y1) with no ground: feet there cannot grip, segments there have no friction
         or belly drag (nothing to drag on). A body that leaves too many segments over a gap without support falls in.
All coordinates are world coordinates. World() with no posts or gaps changes nothing.
course(kind, rng) builds the training/test courses: 'posts' (random posts in a 4 m wide lane ahead), 'gaps' (bands across
the path), 'mixed', 'wall' (a wall across the path with an opening), or 'flat' (empty)."""
import numpy as np

BODY_R = 0.3


class World:
    def __init__(self, posts=(), gaps=()):
        self.posts = np.asarray(posts, float).reshape(-1, 3); self.gaps = np.asarray(gaps, float).reshape(-1, 4)

    def empty(self): return len(self.posts) == 0 and len(self.gaps) == 0

    def ground(self, p):
        """(k, 2) world points -> True where there is ground to grip (not in a gap, not on a post)."""
        ok = np.ones(len(p), bool)
        for x0, y0, x1, y1 in self.gaps: ok &= ~((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1))
        for x, y, r in self.posts: ok &= ((p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2) > r * r
        return ok

    def contact(self, p, rad=BODY_R):
        """(k, 2) world points with radius rad -> penetration depth (k,) (0 = free) and outward normal (k, 2) from the
        deepest post."""
        depth = np.zeros(len(p)); nrm = np.zeros((len(p), 2))
        for x, y, r in self.posts:
            d = p - [x, y]; dist = np.sqrt((d ** 2).sum(1)) + 1e-9; pen = r + rad - dist; m = pen > depth
            depth[m] = pen[m]; nrm[m] = d[m] / dist[m, None]
        return depth, nrm

    def sense(self, p, heading, reach=1.5, spread=0.5):
        """Two antennae at a head point p (2,) with heading: distance-based activation in [0, 1] of the nearest post
        within reach on the left and on the right (1 = touching)."""
        out = np.zeros(2)
        for k, s in enumerate((1, -1)):
            a = heading + s * spread; tip = np.array([np.cos(a), np.sin(a)])
            for x, y, r in self.posts:
                d = np.array([x, y]) - p; along = d @ tip
                if along <= 0: continue
                off = abs(d @ np.array([-tip[1], tip[0]]))
                if off < r + 0.2: out[k] = max(out[k], np.clip(1 - (along - r) / reach, 0, 1))
        return out


def course(kind, rng, length=40.0):
    posts, gaps = [], []
    if kind in ('posts', 'mixed'):
        x = 4.0
        while x < length:
            posts.append((x, rng.uniform(-1.5, 1.5), rng.uniform(0.3, 0.7))); x += rng.uniform(3.0, 6.0)
    if kind in ('gaps', 'mixed'):
        x = 5.0
        while x < length:
            w = rng.uniform(0.6, 1.6); gaps.append((x, -50, x + w, 50)); x += w + rng.uniform(4.0, 8.0)
    if kind == 'wall':                                                   # a wall across the path; the opening is off to one side
        y0 = rng.choice([-1, 1]) * rng.uniform(2.0, 4.0)
        for y in np.arange(-10, 10.01, 0.5):
            if abs(y - y0) > 1.0: posts.append((8.0, y, 0.3))
    return World(posts, gaps)
