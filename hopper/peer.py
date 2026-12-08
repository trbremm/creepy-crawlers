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


def scenes(B, rng, T_brain, dmin=DMIN, dmax=DMAX, off=0.25, pre=0):
    """B peering scenes: leaf at distance d and bearing offset o from straight ahead (the body faces roughly toward it, stands still,
    and sways its head sideways). The first `pre` eye ticks hold the head still (the eye settles while the body turns to face the leaf,
    as in the board). Returns brightness [pre + T_eye, B, N], d [B]."""
    d = rng.uniform(dmin, dmax, B); o = rng.uniform(-off, off, B); T = T_brain * SUBP; t = np.arange(-pre, T)[:, None]
    lat = np.where(t < 0, 0.0, sway(t)); az = np.arctan2(d * np.sin(o) - lat, d * np.cos(o)); dist = np.hypot(d * np.sin(o) - lat, d * np.cos(o))
    return blob(az, dist).astype(np.float32), d


@torch.no_grad()
def parallax(seed, x, m=1.0, rng=None, exact_up=False, pre=0):
    """brightness [pre + T_eye, B, N] -> rectified parallax D [T_brain, B] through the frozen eye (seed) and upstream parts at density m;
    the first `pre` eye ticks only settle the eye"""
    T, B, _ = x.shape; eye = EyeB(seed, B, m, rng); up = Upstream(B, m, rng, exact_up); out = []
    for t in range(T):
        a = eye.step(x[t])
        if t >= pre and (t - pre + 1) % SUBP == 0: k = len(out); out.append(seam_sign(k) * up.step(a[:, 1]))
    return torch.stack(out)
