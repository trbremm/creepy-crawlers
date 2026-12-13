"""The choice dial: a head on a ring, after the Turing machine's head ribbon (owner 12-09 14:32: "Could the head ribbon idea of the
Turing machine help us with the decision making in the integrator? ... Overlapping heads like clockwork and different waves controlling
them sounds like a sophisticated design out of simple components"). Log 2026-12-09 (decision volume, dial).

THE DIAL. The two-way relay (library/twoway.py) closed into a ring of N slices. It carries one HEAD: a domain of +0.8 arrows over half the
ring, -0.8 over the other half (two fronts; a narrow bump dies on the ring, a half-ring domain survives 1000 random moves at 1x-3x).
A forward tick turns the head one slice one way, a backward tick (the same points, G negated) the other way; between ticks the ring is
not stepped, so the head stays where it is: the head's place IS the commitment. The head's angle is the ring's own arrow
(sum over slices of x (cos, sin) of the slice's angle): a hand on a dial, read by the field port with nothing trained.

THE OPTIONS are fixed places on the dial: forage 0 deg, flee 120 deg, rest 240 deg. Each option's URGE pulls on the head: the urge arrow
U = sum_k u_k (cos phi_k, sin phi_k) (arrows summed, as the arrow adders do), and the head turns toward U at a rate set by the torque
|U| sin(angle(U) - head): a pending count fires a tick at half a tick pending (the drive counters' spike maker), at most one per brain tick.
So the head travels through the dial at one slice per tick, flickers that do not last cannot move it, and it rests where the pull is balanced.
GATES are read from the head: g_k = clip(cos(head - phi_k), 0, 1) (flee and rest; forage is what is left).

Hand-written (scaffolds): the urges (as the hand teacher's terms), the torque (a cross product) and the spike maker.
  python decide/dial.py   -> bench: the head follows a moving target at density 0.5-3x (decide/results/dial_bench.json)"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, lib, twoway as TW
DN.KEEP_HEAR = False
DPART, DN_SL = os.environ.get('DPART', 'twoway_s2'), int(os.environ.get('DN', '12'))
PHI = dict(forage=0.0, flee=2 * math.pi / 3, rest=4 * math.pi / 3)


class Dial:
    """W dials at once. tick(dirn) with dirn in {-1, 0, +1} per world; angle() -> head angle [W]"""
    def __init__(self, W, m=1.0, seed=0, part=DPART, n=DN_SL, start=0.0):
        p = lib.load(part) if isinstance(part, str) else part; rng = lambda: np.random.default_rng(seed)
        self.fw = DN.DenseStrip([p] * n, m, True, rng(), loop=True); self.bw = DN.DenseStrip([TW.flip(p)] * n, m, True, rng(), loop=True)
        self.n, self.W = n, W; ang = 2 * math.pi * self.fw.sl.float() / n
        x = torch.where(torch.cos(ang - start) > 1e-6, 0.8, -0.8)            # half ring +0.8, centred on start
        self.h = (x * torch.cos(self.fw.th))[None].repeat(W, 1); self.ar = self.fw.arrows(self.h)
        self.c = torch.tensor(np.stack([np.cos(2 * np.pi * np.arange(n) / n), np.sin(2 * np.pi * np.arange(n) / n)], 1), dtype=torch.float32)
        hk = os.environ.get('DHEAT', '')                                   # ring links x k (log 2026-12-09 2201): a number, or 'sleep'
        self.k = (head_k(part, m, seed, n) if hk == 'sleep' else float(hk)) if hk else 1.0
        if self.k != 1.0: self.fw.W = self.fw.W * self.k; self.bw.W = self.bw.W * self.k

    @torch.no_grad()
    def tick(self, dirn):
        dirn = np.asarray(dirn)
        for d, st in ((1, self.fw), (-1, self.bw)):
            mk = dirn == d
            if mk.any():
                h, ar = st.step(self.h); m = torch.tensor(mk)
                self.h = torch.where(m[:, None], h, self.h); self.ar = torch.where(m[:, None, None], ar, self.ar)

    def vec(self):
        """the head as an arrow: sum over slices of x times the slice's direction (length ~ how clean the head is)"""
        return (self.ar[:, :, 0:1] * self.c[None]).sum(1).numpy() / (self.n / math.pi)

    def angle(self):
        v = self.vec(); return np.arctan2(v[:, 1], v[:, 0])


KGRID = [0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5]
_REF = {}


def held_len(part, m, seed, n, k, T=400, B=16):
    """probe: B clean heads on this instance's own ring (links x k) moved in runs of 2-6 ticks, each run a random way (as a head travels between options), for T ticks;
    returns the 10th percentile of head length over the second half (no world, no teacher; own rng)"""
    os.environ['DHEAT'], old = '', os.environ.get('DHEAT', '')
    try: d = Dial(B, m, seed, part, n)
    finally: os.environ['DHEAT'] = old
    d.fw.W = d.fw.W * k; d.bw.W = d.bw.W * k; rng = np.random.default_rng(7); dirn = rng.choice([-1, 1], B); left = rng.integers(1, 9, B); L = []
    for t in range(T):
        d.tick(dirn); left -= 1; sw = left <= 0; dirn = np.where(sw, rng.choice([-1, 1], B), dirn); left = np.where(sw, rng.integers(2, 7, B), left)
        if t >= T // 2: L.append(np.hypot(*d.vec().T))
    return float(np.percentile(np.concatenate(L), 10))


def head_k(part, m, seed, n=DN_SL):
    """heat sleep for the dial (log 2026-12-09 2201): the smallest link scale k whose probe heads stay as long (10th percentile, within 10%)
    as the SAME part's heads at its exact 1x cloud (k = 1). Energy kit: the ring is not hot at ½x (rho .78-.89 like 1x, <4% saturated)
    but its head runs cold (shorter, dies)."""
    key = part if isinstance(part, str) else id(part)
    if key not in _REF: _REF[key] = held_len(part, 1.0, 0, n, 1.0)
    if m == 1.0: return 1.0
    for k in KGRID:
        if held_len(part, m, seed, n, k) >= 0.9 * _REF[key]: return k
    return KGRID[-1]


class Clockwork:
    """two hands, as a clock's (owner 14:33: "overlapping heads like clockwork and different waves controlling them"): a fast WANT dial
    pulled by the urges, and a slow ACT dial pulled toward the want hand, ticked only on every FOLLOW-th beat of a clock wave.
    The gates are read from the act hand. step(u) as Chooser."""
    def __init__(self, W, m=1.0, seed=0, part=DPART, follow=None):
        self.want = Chooser(W, m, seed, part); self.act = Chooser(W, m, seed + 1, part); self.follow = int(os.environ.get('FOLLOW', '2')) if follow is None else follow; self.t = 0
        self.dirn = self.want.dirn if hasattr(self.want, 'dirn') else np.zeros(W, int)

    def step(self, u):
        self.want.step(u); self.t += 1
        v = self.want.d.vec(); L = np.maximum(np.hypot(*v.T), 1e-6)
        if self.t % self.follow == 0:                        # the slow wave's beat: the act hand is pulled toward the want hand
            ua = np.stack([v[:, 0] / L, v[:, 1] / L], 1)     # as an urge arrow: expressed on the three option places
            self.act.rate_override = True; gf, gr, a = self.act.step_arrow(ua)
        else: gf, gr, a = self.act.read()
        self.dirn = self.want.dirn; return gf, gr, a


class Chooser:
    """urges -> torque -> ticks -> the dial; gates read from the head. step(u) with u [W, 3] urges (forage, flee, rest) -> (g_flee, g_rest)"""
    def __init__(self, W, m=1.0, seed=0, part=DPART, rate=None, plast=None):
        self.d = Dial(W, m, seed, part); self.q = np.zeros(W); self.rate = float(os.environ.get('DRATE', '1.5')) if rate is None else rate
        # plastic pull links (neurons/plastic.py Rule, here on the 3 urge links): u_eff = u (1 + tanh s), s <- (1 - lam) s + eta (a u post + b u + c post),
        # post = how much the head sits on that option (clip cos). plast [W, 5] = (eta, lam, a, b, c); None or eta 0: off
        if plast is None and os.environ.get('PLAST'): plast = [float(x) for x in os.environ['PLAST'].split(',')]
        self.plast = None if plast is None else np.broadcast_to(np.asarray(plast, float), (W, 5)).copy(); self.s = np.zeros((W, 3))
        self.e = np.array([[math.cos(PHI[k]), math.sin(PHI[k])] for k in ('forage', 'flee', 'rest')])

    def read(self):
        a = self.d.angle(); return np.clip(np.cos(a - PHI['flee']), 0, 1), np.clip(np.cos(a - PHI['rest']), 0, 1), a

    def step_arrow(self, U):
        """pulled by an arrow U [W, 2] directly"""
        return self.step(None, U)

    def step(self, u, U=None):
        if u is not None and self.plast is not None:
            ph = self.d.angle(); post = np.clip(np.cos(ph[:, None] - np.array([PHI['forage'], PHI['flee'], PHI['rest']])[None]), 0, 1)
            P = self.plast; ue = u * (1 + np.tanh(self.s))
            self.s = (1 - P[:, 1:2]) * self.s + P[:, 0:1] * (P[:, 2:3] * u * post + P[:, 3:4] * u + P[:, 4:5] * post); u = ue
        U = u @ self.e if U is None else U; hd = self.d.vec(); hn = hd / np.maximum(np.hypot(*hd.T), 1e-6)[:, None]
        torque = hn[:, 0] * U[:, 1] - hn[:, 1] * U[:, 0]                 # |U| sin(angle(U) - head)
        self.q += self.rate * torque; dirn = np.where(self.q >= 0.5, 1, np.where(self.q <= -0.5, -1, 0))
        self.q = np.clip(self.q - dirn, -1, 1); self.d.tick(dirn); self.dirn = dirn
        a = self.d.angle(); return np.clip(np.cos(a - PHI['flee']), 0, 1), np.clip(np.cos(a - PHI['rest']), 0, 1), a


def bench(part, m, seed, T=600, B=16):
    """the target jumps between the three options every 40-120 ticks; urge 1 on it. Error = head angle vs target (deg) after 10 ticks
    of settling, and how many heads survive (vector length > 0.3)"""
    rng = np.random.default_rng(100 + seed); ch = Chooser(B, m, seed, part); tgt = np.zeros(B, int); left = rng.integers(40, 120, B); errs = []; alive = []
    since = np.zeros(B)
    for t in range(T):
        left -= 1; sw = left <= 0; tgt = np.where(sw, rng.integers(0, 3, B), tgt); left = np.where(sw, rng.integers(40, 120, B), left); since = np.where(sw, 0, since + 1)
        u = np.eye(3)[tgt]; _, _, a = ch.step(u)
        phi = np.array([PHI['forage'], PHI['flee'], PHI['rest']])[tgt]; e = np.degrees(np.abs(np.angle(np.exp(1j * (a - phi)))))
        ok = since > 10; errs.extend(e[ok].tolist()); alive.append(float((np.hypot(*ch.d.vec().T) > 0.3).mean()))
    e = np.array(errs); return dict(part=part, m=m, seed=seed, err_med=float(np.median(e)), err_p90=float(np.percentile(e, 90)), right=float((e < 60).mean()), alive_end=alive[-1], alive_min=min(alive))


if __name__ == '__main__':
    out = []
    for part in os.environ.get('PARTS', 'twoway_s1,twoway_s2,twoway_s3').split(','):
        for m in (0.5, 1.0, 2.0, 3.0):
            for s in range(1 if m == 1 else 2):
                r = bench(part, m, s); out.append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(os.path.join(HERE, 'results', f'dial_bench{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
