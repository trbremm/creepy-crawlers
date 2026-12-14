"""Peering for range: the grasshopper sways its head sideways and reads the parallax of a target (log 2026-12-09 00:16).
Shared by the range school (hopper/range_school.py) and the board (hopper/hopper.py). Every part here is a frozen shelf part:
  eye    mirror-paired bearing eye chi_mirpair_s<k> (vision/), N = 24 columns, one eye tick per physics step
  delay  relay_avg_s3 chain (library/parts), NDELAY slices: the eye arrow's y enters the head and comes out NDELAY brain ticks later
  diff   arrow adder sum_avg_s1 (fly/sumcell.py) with a half-turn seam on the delayed join: D = y(now) - y(delayed)
One brain tick = SUBP physics steps (eye ticks); the sway has period PB brain ticks (PB * SUBP eye ticks)."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'vision'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
import density as DN, lib
import eye as E, stack as SK
DN.KEEP_HEAR = False
N, SUBP, PB, AMP = 24, 3, 24, 0.6                  # eye columns; physics steps per brain tick; sway period (brain ticks); sway amplitude (m)
NDELAY = int(os.environ.get('NDELAY', '11'))        # relay slices (+1 tick at the field join = half a sway)
FR, DMIN, DMAX, C0, CS = 0.4, 2.0, 10.0, 6.0, 5.0   # leaf radius; distances schooled; range code c = (d - C0) / CS
SEAMLAG = int(os.environ.get('SEAMLAG', '-2'))    # brain ticks between the sway motor's phase and the parallax it causes at the seam (measured, log 00:16)
GY = float(os.environ.get('GY', '8'))             # wiring gain on the eye arrow's y before the delay line (the relay's noise floor is ~0.1)
DELAY_PART, DIFF_PART = os.environ.get('DELAY_PART', 'relay_avg_s3'), os.environ.get('DIFF_PART', 'sum_avg_s1')


def code(d): return (np.asarray(d) - C0) / CS
def uncode(c): return C0 + CS * np.asarray(c)


def blob(az, dist):
    """brightness per column [..., N] of a leaf at bearing az (rad, + = left) and distance dist (m): as fly/fly.py and vision/bearing.py"""
    az, dist = np.asarray(az, float)[..., None], np.asarray(dist, float)[..., None]
    ph = 2 * np.pi * np.arange(N) / N; dd = np.remainder(ph - az + np.pi, 2 * np.pi) - np.pi; acc = 0.5 * 2 * np.pi / N; size = np.arctan(FR / dist)
    return 0.05 + 0.6 * np.exp(-dd ** 2 / (2 * (acc ** 2 + size ** 2)))


def sway(t_eye): return AMP * np.sin(2 * np.pi * np.asarray(t_eye) / (PB * SUBP))      # sideways head offset (m, + = left) at eye tick t


SWAY = os.environ.get('SWAY', 'sine')               # sine: the hand sway motor and seam; ring: both from one shelf relay ring (log 2026-12-13)
NRING, KSEAM = int(os.environ.get('NRING', '10')), int(os.environ.get('KSEAM', '4'))
RING_PART, GSW = os.environ.get('RING_PART', 'relay_avg_s3'), float(os.environ.get('GSW', '1.45'))
NORM, RAMP = int(os.environ.get('NORM', '1')), 0.79   # NORM: divide by the ring's own mean |x| (its amplitude at this density; 0.79 at 1x)


class RingSway:
    """the sway motor and its seam from ONE shelf relay ring (log 2026-12-13, thread "Replace handwritten parts with trained ones"):
    NRING relay slices closed through a half-turn seam on the join run as a clock of period ~2(NRING + 1) brain ticks (23 at NRING 10).
    The ring's slices hold the last half period of a square wave; their MEAN is a triangle wave: the sway command u = GSW x mean (GSW
    1.45, a wiring gain picked by a scan at 1x: the triangle needs ~13% more swing than the sine for the same range). NORM=1 divides
    the mean by the ring's own mean |x| (x 0.79, its 1x value): the relay's resting amplitude shrinks 4-7% at 2x-3x, and a smaller
    sway reads as a farther leaf (range seed 3: +1.1 m bias at 2x-3x without it). The head follows u linearly across the SUBP eye ticks of a brain tick (the body).
    The parallax seam is switched by the same ring: seam = -sign(x of slice KSEAM), the square wave KSEAM ticks late, which leads the
    triangle's zero crossings as the hand seam leads the sine (KSEAM chosen by a scan at 1x). Born at the start of each peer: the join
    hears +1 for NRING + 1 ticks (fills the ring), then its own last slice turned half round. step() -> (u [B], seam [B]) per brain tick"""
    def __init__(self, B, m=1.0, rng=None, n=None, kseam=None):
        sys.path.insert(0, os.path.join(ROOT, 'memory')); import latch as LT
        self.n = n or NRING; self.k = KSEAM if kseam is None else kseam; self.t = 0; self.B = B
        self.ring = LT.Ring(lib.load(RING_PART), self.n, m, int((rng or np.random.default_rng(0)).integers(1 << 30)), B)
    @torch.no_grad()
    def step(self):
        j = torch.ones(self.B) if self.t < self.n + 1 else -self.ring.last(); self.t += 1
        x = self.ring.step(j).numpy(); g = np.abs(x).mean(1) if NORM else RAMP
        return GSW * RAMP * x.mean(1) / np.maximum(g, 1e-3), (-np.sign(x[:, self.k]) if self.k >= 0 else np.ones(self.B))   # KSEAM=-1: seam held (control)

    def trace(self, T_brain):
        """u [T_brain + 1, B] and seam [T_brain, B]: the whole peer at once (u[k] is the command at the end of brain tick k - 1, u[0] = 0)"""
        us, ss = [np.zeros(self.B)], []
        for k in range(T_brain):
            u, sg = self.step(); us.append(u); ss.append(sg)
        return np.array(us), np.array(ss)


PEERSTOP, LPEER = os.environ.get('PEERSTOP', 'count'), int(os.environ.get('LPEER', '54'))


class PeerTimer:
    """how long to peer from shelf parts (log 2026-12-14 03:37): the sway ring's birth kick (+1 for NRING + 1 brain ticks) also enters a
    line of LPEER relay slices; peering ends when it arrives at the line's end, read by one copy of the trained compare part
    s((x_end + 1) / 2, .7). The duration is the line's length (54 slices: 60 brain ticks at 1x, the hand's PEER_T; 57 slices gave 61-64 and lost leaves because
    the range is read at another sway phase, log 2026-12-14 03:37). step() -> done (bool), per brain tick"""
    def __init__(self, m=1.0, rng=None, cmp='compare_g4_avg_s1'):
        sys.path.insert(0, os.path.join(ROOT, 'memory')); import latch as LT, compare_school as CS
        rng = rng or np.random.default_rng(0); self.t = 0
        self.line = LT.Ring(lib.load(RING_PART), LPEER, m, int(rng.integers(1 << 30)), 1)
        self.c = CS.Comparator(lib.load(cmp), 1, m, rng, lib.meta(cmp)['port']['gain'])
    @torch.no_grad()
    def step(self):
        j = torch.ones(1) if self.t < NRING + 1 else torch.zeros(1); self.t += 1
        x = self.line.step(j)[0, -1].item(); return bool(self.c.step(np.array([(x + 1) / 2]), np.array([0.7]))[0] > 0)


FACESTOP = os.environ.get('FACESTOP', 'hand')


class FaceGate:
    """when the leaf is centred, from shelf parts (log 2026-12-14): the window |angle| < .06 rad as two copies of the trained compare part
    (a' = .5 + angle: s(a', .44) and s(.56, a')) ANDed by a third (s((s1 + s2 + 2) / 4, .75)); "held for 10 steps" as the mean of a
    10-slice relay line fed by the AND, read by a fourth copy, s((mean + 1) / 2, .9). step(angle) -> done (bool), every physics step"""
    def __init__(self, m=1.0, rng=None, cmp='compare_g4_avg_s1', n=10):
        sys.path.insert(0, os.path.join(ROOT, 'memory')); import latch as LT, compare_school as CS
        rng = rng or np.random.default_rng(0); p = lib.load(cmp); g = lib.meta(cmp)['port']['gain']
        self.c = [CS.Comparator(p, 1, m, rng, g) for _ in range(4)]; self.line = LT.Ring(lib.load(RING_PART), n, m, int(rng.integers(1 << 30)), 1)
    @torch.no_grad()
    def step(self, ang):
        a = np.array([0.5 + float(ang)]); s1 = self.c[0].step(a, np.array([0.44])); s2 = self.c[1].step(np.array([0.56]), a)
        w = self.c[2].step((s1 + s2 + 2) / 4, np.array([0.75])); x = self.line.step(torch.tensor(w, dtype=torch.float32)).numpy()
        return bool(self.c[3].step((x.mean(1) + 1) / 2, np.array([0.9]))[0] > 0)


def ring_lat(u, T_eye):
    """head offset (m) at eye ticks 0..T_eye-1 from the ring's commands u [T_brain + 1, B]: linear across each brain tick's SUBP eye ticks"""
    t = np.arange(T_eye); k = t // SUBP; f = (t % SUBP + 1) / SUBP
    return AMP * (u[k] + (u[np.minimum(k + 1, len(u) - 1)] - u[k]) * f[:, None])


def extremes(T):
    """brain ticks at the sway extremes (left at PB/4, right at 3PB/4 of each period)"""
    return [t for t in range(T) if t % PB in (PB // 4, 3 * PB // 4)]


class EyeB:
    """the shelf eye run on B scenes at once (mirror pair = the ring on the scene and on its mirror image, read-outs averaged)"""
    def __init__(self, seed, B, m=1.0, rng=None):
        p = E.load(f'chi_mirpair_s{seed}', seed); self.S = SK.Stack([p], N, m, rng or np.random.default_rng(seed), jitter=(m != 1))
        self.mi = E.mirror_idx(N); self.B = B; self.h = torch.zeros(2 * B, self.S.n)

    @torch.no_grad()
    def step(self, b):
        x = torch.as_tensor(b, dtype=torch.float32); x = torch.cat([x, x[:, self.mi]], 0); S = self.S
        drive = (x[:, S.col][..., None] * S.gin).sum(-1) + S.bias
        self.h = (1 - E.W2.ALPHA) * self.h + E.W2.ALPHA * torch.tanh(S.A * self.h + self.h @ S.W.T + drive)
        o = S.readout(self.h)[:, 0]; o = 0.5 * (o[:self.B] + o[self.B:][:, self.mi]); return E.arrow(o)        # [B, 2]


class Upstream:
    """delay line (relay chain) and parallax adder, B copies; step(y [B]) -> D [B] (one brain tick)"""
    def __init__(self, B, m=1.0, rng=None, exact=False):
        rng = rng or np.random.default_rng(0); self.exact = exact; self.B = B
        if exact: self.buf = [torch.zeros(B)] * (NDELAY + 1); self.d = torch.zeros(B); return
        self.rel = DN.DenseStrip([None] + [lib.load(DELAY_PART)] * NDELAY, m, True, rng); self.hr = self.rel.zeros(B)
        self.add = DN.DenseStrip([None, lib.load(DIFF_PART), None], m, True, rng); self.ha = self.add.zeros(B); self.late = torch.zeros(B)

    @torch.no_grad()
    def step(self, y):
        y = GY * torch.as_tensor(y, dtype=torch.float32)
        if self.exact:
            yd = self.buf.pop(0); self.buf.append(y.clone()); out = self.d; self.d = y - yd; return out
        z = torch.zeros_like(y)
        self.hr, ar = self.rel.step(self.hr, torch.stack([y, z], 1)[:, None]); yd = self.late; self.late = ar[:, -1, 0]     # delayed y (relay tail)
        self.ha, aa = self.add.step(self.ha, torch.stack([torch.stack([y, z], 1), -torch.stack([yd, z], 1)], 1)); return aa[:, 1, 0]


def seam_sign(t):
    """the sway-locked half-turn seam on the parallax join: at brain tick t the seam is in (D -> -D) while the head moves one way and out
    while it moves the other, so the parallax arrives rectified (always >= 0 in the clean case). The sway motor's own phase drives it: an
    operation (a seam switched by the motor), not a trained part. D(t) ~ y(t - 1) - y(t - 13) ~ -2 sin(2 pi (t - 1) / PB)."""
    return -1.0 if math.sin(2 * math.pi * (t - SEAMLAG) / PB) > 0 else 1.0


def scenes(B, rng, T_brain, dmin=DMIN, dmax=DMAX, off=0.25, pre=0, lat_eye=None):
    """B peering scenes: leaf at distance d and bearing offset o from straight ahead (the body faces roughly toward it, stands still,
    and sways its head sideways). The first `pre` eye ticks hold the head still (the eye settles while the body turns to face the leaf,
    as in the board). Returns brightness [pre + T_eye, B, N], d [B]."""
    d = rng.uniform(dmin, dmax, B); o = rng.uniform(-off, off, B); T = T_brain * SUBP; t = np.arange(-pre, T)[:, None]
    lat = np.where(t < 0, 0.0, sway(t)) if lat_eye is None else np.concatenate([np.zeros((pre, B)), lat_eye[:T]], 0); az = np.arctan2(d * np.sin(o) - lat, d * np.cos(o)); dist = np.hypot(d * np.sin(o) - lat, d * np.cos(o))
    return blob(az, dist).astype(np.float32), d


@torch.no_grad()
def parallax(seed, x, m=1.0, rng=None, exact_up=False, pre=0, seams=None):
    """brightness [pre + T_eye, B, N] -> rectified parallax D [T_brain, B] through the frozen eye (seed) and upstream parts at density m;
    the first `pre` eye ticks only settle the eye"""
    T, B, _ = x.shape; eye = EyeB(seed, B, m, rng); up = Upstream(B, m, rng, exact_up); out = []
    for t in range(T):
        a = eye.step(x[t])
        if t >= pre and (t - pre + 1) % SUBP == 0:
            k = len(out); sg = seam_sign(k) if seams is None else torch.tensor(seams[k], dtype=torch.float32); out.append(sg * up.step(a[:, 1]))
    return torch.stack(out)
