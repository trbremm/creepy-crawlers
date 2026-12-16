"""Drives by integration (log 2026-12-09 13:54, decision volume step 6; owner: "the better integrator will solve a lot of things").

An up/down counter made of a chain part that shifts either way (library/twoway.py Tape): a thermometer code, a run of FULL arrows
from the head then EMPTY ones. One UP tick shifts FULL in at the head (the run grows a slice); one DOWN tick steps the end-for-end
mirror (the same points and state, the links' direction term negated) and shifts EMPTY in at the tail (the run shrinks a slice).
Not stepped between ticks: it holds for any time, with no leak. Full and empty saturate by themselves (an UP on a full chain shifts
FULL into FULL). Level = mean arrow x over the chain, rescaled 0..1; no trained read-out.

Drives (replace the meadow scaffolds hunger = 1 - energy and fatigue = the body's fatigue, which the brain could read directly):
  hunger   UP spikes from a clock (1 per STARVE / NS s: time without food), DOWN bursts on the 'ate' sense (EAT_E x NS ticks a meal)
  fatigue  UP spikes from effort (TIRE x speed^2 x NS per s, from the speed sense), DOWN spikes while still (REST_F x NS per s)
The spike makers (rate sense -> spikes, one tick of the chain per brain tick at most) are the only hand-written part; they copy the
meadow's rates, as a sense would be tuned to its body. Birth levels as the meadow's (hunger .3, fatigue .2).
  python decide/integrator.py   -> bench: counter level vs the exact count, shelf relay (its mirror) and twoway parts, density 0.5-3x"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import lib, twoway as TW
import meadow as WD
NS = int(os.environ.get('INS', '16')); FULL = TW.FULL
IPART = os.environ.get('IPART', 'twoway_s1')
FEED = os.environ.get('FEED', 'speed')         # what the fatigue counter counts: the speed sense (old) or the motor's drive copy (log 2026-12-09 effort)
HCLOCK, HNS = int(os.environ.get('HCLOCK', '0')), int(os.environ.get('HNS', '50'))   # hunger clock from a relay ring + compare part (log 2244)
LEVEL = os.environ.get('ILEVEL', 'probe')     # read-out: mean (fixed +-FULL scale), probe (power-on calibration probe), count (slices with x > 0)


class Counter:
    """W up/down counters at once (one per world). level() in 0..1"""
    def __init__(self, W, m=1.0, seed=0, part=IPART, ns=NS, start=0.0):
        self.tp = TW.Tape(lib.load(part) if isinstance(part, str) else part, ns, m, seed, W); self.W, self.ns = W, ns
        self.lo, self.hi = -FULL, FULL
        for _ in range(ns + 2): self.tick(np.zeros(W, bool), np.ones(W, bool))
        if LEVEL == 'probe':          # power-on calibration probe (no training): read the empty and the full chain, rescale between them
            lo = self.mean()
            for _ in range(ns + 2): self.tick(np.ones(W, bool), np.ones(W, bool))
            hi = self.mean()
            for _ in range(ns + 2): self.tick(np.zeros(W, bool), np.ones(W, bool))
            self.lo, self.hi = lo, hi
        k = int(round(start * ns))
        for _ in range(k): self.tick(np.ones(W, bool), np.ones(W, bool))

    @torch.no_grad()
    def tick(self, up, mask):
        """up [W] bool: UP (True) or DOWN (False) tick, only where mask"""
        if not mask.any(): return
        h0, a0 = self.tp.h, self.tp.ar; up = torch.tensor(up)
        self.tp.step(up, torch.where(up, torch.tensor(FULL), torch.tensor(-FULL)))
        mk = torch.tensor(mask); self.tp.h = torch.where(mk[:, None], self.tp.h, h0); self.tp.ar = torch.where(mk[:, None, None], self.tp.ar, a0)

    def mean(self): return self.tp.ar[:, 1:self.tp.S - 1, 0].mean(1).numpy()

    def level(self):
        if LEVEL == 'count': return (self.tp.ar[:, 1:self.tp.S - 1, 0] > 0).float().mean(1).numpy()
        return np.clip((self.mean() - self.lo) / (self.hi - self.lo), 0, 1)


class RingClock:
    """the hunger clock from shelf parts (log 2026-12-12 22:44, plan (a)): a shelf relay ring of n = 4 slices closed through a half-turn
    seam is a clock of period about 2(n + 1) = 10 ticks at 0.5x-3x (memory/latch.py, results/ring.json). One tick per lap: the rising
    front past slice 0 and not yet at slice 2 (x0 > 0 and x2 < 0; chosen by a scan of slice pairs and thresholds through the comparators,
    log 2244: 26 ticks in 260 at 1x-3x, 1.00-1.04 ticks per lap), read by three copies of the trained compare part on arrows mapped
    to 0..1: s1 = s(x0', .5), s2 = s(.5, x2'), tick = s((s1 + s2 + 2) / 4, .75) > 0 (an AND).
    The 3-tick kick at birth (the ring starts empty, a +1 on the join starts it) is the only hand input. step() -> tick [W] bool"""
    def __init__(self, W, m=1.0, seed=0, relay=os.environ.get('HRELAY', 'relay_avg_s3'), cmp=os.environ.get('HCMP', 'compare_g4_avg_s1'), n=4, free=False):
        sys.path.insert(0, os.path.join(ROOT, 'memory')); import latch as LT, compare_school as CS
        rng = np.random.default_rng(500 + seed); self.ring = LT.Ring(lib.load(relay), n, m, 500 + seed, W)
        p = lib.load(cmp); g = lib.meta(cmp)['port']['gain']; self.c = [CS.Comparator(p, W, m, rng, g) for _ in range(3)]
        self.t = 0; self.W = W; self.z = np.zeros(W); self.free = free; self.n = n
    @torch.no_grad()
    def step(self):
        if self.free:                                                                       # FREE: no seam, a +1/-1 pattern written once at birth circulates (lap ~ n+1.3)
            j = torch.ones(self.W) if self.t < 3 else (-torch.ones(self.W) if self.t < self.n + 1 else self.ring.last()); self.t += 1
        else: j = torch.ones(self.W) if self.t < 3 else -self.ring.last(); self.t += 1     # half-turn seam on the join (x -> -x)
        x = (self.ring.step(j).numpy() + 1) / 2                                            # arrows -1..1 -> 0..1, the compare part's range
        s1 = self.c[0].step(x[:, 0], self.z + 0.5); s2 = self.c[1].step(self.z + 0.5, x[:, 2])     # x0 > 0 and x2 < 0 (the rising front)
        return self.c[2].step((s1 + s2 + 2) / 4, self.z + 0.75) > 0                         # AND: both above 0


class FatigueTicks:
    """fatigue's spike makers from shelf parts (log 2026-12-13 03:03): two relay rings with a half-turn seam and copies of the trained
    compare part. Ring B (n=3, lap tick ~.127 per tick, read as in RingClock) paces both ways; ring A (n=4, period ~10) is the PWM wave.
      rest   dn = AND(s(STILL, v), tick_B)                       (.127 per tick vs the body's REST_F x NS x DT = .133)
      effort up = AND(s(.12 + SPAN w^2, xA0'), tick_B)          (duty of the PWM rises with w^2; SPAN sets the full-effort duty)
    SPAN is the one geometry constant (set once at 1x; FSPAN env). step(v, w) -> (up, dn) [W] bool
    FAILED for effort (log 2026-12-13 03:03, `python decide/integrator.py fatigue` / `prescaler`): the PWM duty is graded and monotone in
    w^2 (.10-.40 at 1x), but both clocks have even periods (8 and 10 ticks: a half-turn ring's period is 2 laps), so ring B's tick samples
    only 5 phases of ring A and the effort rate locks to 0 or a few fixed values that change with density. Dividing the PWM by a two-way
    dial of 12 instead (prescaler_bench) gives the right mean rate (PWM/12: .033 at w = 1 vs .036) but its carry, a one-tick coincidence
    of the shift and the head at slice 0, is too brief for the compare part (~3-tick settling): 0 ticks at 1x. Rest (still AND tick_B)
    works: .125 per tick vs .133 where ring B ticks once per lap. Kept for the record; Drives uses it only with FTICKS=1."""
    def __init__(self, W, m=1.0, seed=0, relay=os.environ.get('HRELAY', 'relay_avg_s3'), cmp=os.environ.get('HCMP', 'compare_g4_avg_s1'), span=None):
        sys.path.insert(0, os.path.join(ROOT, 'memory')); import latch as LT, compare_school as CS
        free = int(os.environ.get('FFREE', '0')); self.B = RingClock(W, m, 40 + seed, relay, cmp, n=6 if free else 3, free=bool(free))
        self.A = LT.Ring(lib.load(relay), 4, m, 600 + seed, W)   # FFREE=1: seamless pacer B, lap ~7.3 (not a divisor of A's 10)
        rng = np.random.default_rng(650 + seed); p = lib.load(cmp); g = lib.meta(cmp)['port']['gain']
        self.c = [CS.Comparator(p, W, m, rng, g) for _ in range(4)]; self.t = 0; self.z = np.zeros(W)
        self.span = span if span is not None else float(os.environ.get('FSPAN', '0.25'))
    @torch.no_grad()
    def step(self, v, w):
        tb = self.B.step().astype(float) * 2 - 1                                             # lap tick of ring B as -1/+1
        j = torch.ones(len(self.z)) if self.t < 3 else -self.A.last(); self.t += 1
        xa = (self.A.step(j).numpy() + 1) / 2
        still = self.c[0].step(self.z + WD.STILL, np.asarray(v, float)); pwm = self.c[1].step(0.12 + self.span * np.asarray(w, float) ** 2, xa[:, 0])
        dn = self.c[2].step((still + tb + 2) / 4, self.z + 0.75) > 0; up = self.c[3].step((pwm + tb + 2) / 4, self.z + 0.75) > 0
        return up, dn


def fatigue_bench(m, seed, T=1500, W=40, span=None):
    """ticks per tick of FatigueTicks vs the body's rates: still lanes (v = 0) and moving lanes at w = 0.2..1 held for T ticks"""
    ws = np.repeat(np.linspace(0.2, 1.0, 5), (W - 4) // 5 + 1)[:W - 4]; v = np.concatenate([np.zeros(4), ws]); w = v.copy()
    F = FatigueTicks(len(v), m, seed, span=span); U = []; D = []
    for t in range(T):
        u, d = F.step(v, w); U.append(u); D.append(d)
    U = np.array(U)[60:].mean(0); D = np.array(D)[60:].mean(0); rest_t = NS * WD.DT * WD.REST_F; eff_t = NS * WD.DT * WD.TIRE
    rows = dict(m=m, seed=seed, rest=round(float(D[:4].mean()), 4), rest_target=round(rest_t, 4), false_rest=round(float(D[4:].mean()), 4))
    for x in np.unique(ws): rows[f'w{x:.1f}'] = [round(float(U[4:][ws == x].mean()), 4), round(eff_t * x * x, 4)]
    rows['false_up_still'] = round(float(U[:4].mean()), 4); return rows


def prescaler_bench(m, seed, span=0.25, T=1500, n=12):
    """FatigueTicks' PWM divided by a two-way dial of n (decide/dial.py): the dial shifts on each PWM tick; an effort tick is read as
    AND(PWM, head edge at slice 0) through compare copies. Returns per effort level the effort ticks per tick, the ideal PWM / n, and the
    share of ticks the edge is seen"""
    import dial as DL, compare_school as CS
    w = np.repeat(np.linspace(0.2, 1.0, 5), 4); W = len(w); F = FatigueTicks(W, m, seed, span=span); D = DL.Dial(W, m, seed, n=n)
    rng = np.random.default_rng(900 + seed); p = lib.load('compare_g4_avg_s1'); g = lib.meta('compare_g4_avg_s1')['port']['gain']
    c = [CS.Comparator(p, W, m, rng, g) for _ in range(5)]; z = np.zeros(W); U = []; P = []; B = []
    with torch.no_grad():
        for t in range(T):
            j = torch.ones(W) if F.t < 3 else -F.A.last(); F.t += 1
            xa = (F.A.step(j).numpy() + 1) / 2; pwm = F.c[1].step(0.12 + span * w ** 2, xa[:, 0])
            x = (D.ar[:, :, 0].numpy() + 1) / 2; b = c[2].step((c[0].step(x[:, 0], z + 0.5) + c[1].step(z + 0.5, x[:, n - 1]) + 2) / 4, z + 0.75)
            up = c[4].step((c[3].step((pwm + 1) / 2, z + 0.5) + b + 2) / 4, z + 0.75) > 0
            D.tick(np.where(pwm > 0, 1, 0)); U.append(up); P.append(pwm > 0); B.append(b > 0)
    U, P, B = (np.array(a)[100:] for a in (U, P, B)); r = dict(m=m, seed=seed)
    for i, x in enumerate(np.linspace(0.2, 1.0, 5)):
        k = slice(4 * i, 4 * i + 4); r[f'w{x:.1f}'] = dict(up=round(float(U[:, k].mean()), 4), pwm_over_n=round(float(P[:, k].mean() / n), 4),
                                                          edge=round(float(B[:, k].mean()), 3), target=round(NS * WD.DT * WD.TIRE * x * x, 4))
    return r


class MealTimer:
    """the meal burst from shelf parts (log 2026-12-12 22:44, plan (b)): a ONE-SHOT TIMER made of a shelf relay delay line, the trained
    compare part and the memory thread's ring bit. The 'ate' pulse enters a line of L relay slices and travels one slice per tick. The bit is
    set by s(ate, .5) and reset when the pulse reaches the last slice, s(x_L', .6) (x > .2). While the bit is held the hunger chain
    ticks down: about L ticks per meal (L is geometry: the meal's size on the chain). step(ate) -> down [W] bool
    FAILED (log 2026-12-12 22:44, step (b), 12-13): right length (17-18 ticks) when it fires, but per seed and density it fires on 0-100% of
    meals, and a second meal mostly fails: a 1-tick event is shorter than the compare part's ~3-tick settling, and the pulse reaches the
    line's end at ~.3 (x' .65), just above the reset threshold. Kept for the record; Drives does not use it."""
    def __init__(self, W, m=1.0, seed=0, L=None, relay=os.environ.get('HRELAY', 'relay_avg_s3'), cmp=os.environ.get('HCMP', 'compare_g4_avg_s1')):
        import density as DN, compare_school as CS, choose as CH
        L = L or int(round(HNS * WD.EAT_E)); rng = np.random.default_rng(700 + seed)
        self.line = DN.DenseStrip([None] + [lib.load(relay)] * L, m, True, rng); self.h = self.line.zeros(W); self.last = np.zeros(W)
        p = lib.load(cmp); g = lib.meta(cmp)['port']['gain']; self.c = [CS.Comparator(p, W, m, rng, g) for _ in range(3)]
        self.bit = CH.BitLatch(W, m, rng); self.bit.comparators = lambda c: c; self.W = W; self.z = np.zeros(W)
    @torch.no_grad()
    def step(self, ate):
        ate = np.asarray(ate, float); f = torch.tensor(np.stack([ate, self.z], 1), dtype=torch.float32)[:, None]
        self.h, ar = self.line.step(self.h, f); xl = (ar[:, -1, 0].numpy() + 1) / 2
        c = 0.5 * (self.c[0].step(ate, self.z + 0.5) - self.c[1].step(xl, self.z + 0.6))        # set on a meal, reset when it leaves the line
        held = self.bit.step(c); return self.c[2].step(held, self.z + 0.5) > 0


class MealBurst:
    """the meal burst from shelf parts, second try (log 2026-12-13, after MealTimer failed): two EVENT STRETCHERS (library/stretch.py: a
    6-slice relay line read front-minus-back by one compare copy) around a delay line of L relay slices and the ring bit. The 'ate' pulse
    is stretched to a clean write u (~4 ticks) that sets the bit; u also travels down the line, and its arrival, stretched again, resets
    it. While the bit is held (compare copy, held > .5) the hunger chain ticks down: about L + 2 ticks per meal (L is geometry, the meal's
    size on the chain). No trained part was retrained. step(ate) -> down [W] bool"""
    def __init__(self, W, m=1.0, seed=0, L=None, relay=os.environ.get('HRELAY', 'relay_avg_s2'), cmp=os.environ.get('HCMP', 'compare_g4_avg_s2')):
        import density as DN, compare_school as CS, choose as CH, stretch as ST
        L = L or int(round(HNS * WD.EAT_E)) - 2; rng = np.random.default_rng(700 + seed); self.z = np.zeros(W, np.float32)
        self.s1 = ST.Stretcher(W, m, rng, relay, cmp); self.s2 = ST.Stretcher(W, m, rng, relay, cmp)
        self.line = DN.DenseStrip([None] + [lib.load(relay)] * L, m, True, rng); self.h = self.line.zeros(W)
        self.bit = CH.BitLatch(W, m, rng); self.bit.comparators = lambda c: c
        self.cd = CS.Comparator(lib.load(cmp), W, m, rng, lib.meta(cmp)['port']['gain'])
    @torch.no_grad()
    def step(self, ate):
        u = self.s1.step(np.asarray(ate, np.float32)).astype(np.float32)
        self.h, ar = self.line.step(self.h, torch.tensor(np.stack([u, self.z], 1))[:, None])
        r = self.s2.step(np.clip(ar[:, -1, 0].numpy(), 0, 1))
        return self.cd.step(self.bit.step(0.5 * (u - r)), self.z + 0.5) > 0


class Drives:
    """hunger and fatigue counted from senses: clock, the 'ate' sense, the speed sense. step(o) -> (hunger, fatigue) [W] each"""
    def __init__(self, W, m=1.0, seed=0, part=IPART):
        self.clock = RingClock(W, m, seed) if HCLOCK else None; self.nh = HNS if HCLOCK else NS    # HCLOCK=1: hunger's time from shelf parts
        self.hc = Counter(W, m, 11 + seed, part, ns=self.nh, start=0.3); self.fc = Counter(W, m, 23 + seed, part, start=0.2)
        self.qh = np.zeros(W); self.qf = np.zeros(W); self.W = W
        self.meal = MealBurst(W, m, seed) if int(os.environ.get('HMEAL', '0')) else None    # HMEAL=1: the meal's size from shelf parts too
        self.fat = FatigueTicks(W, m, seed) if int(os.environ.get('FTICKS', '0')) else None  # FTICKS=1: fatigue's ticks from shelf parts

    @staticmethod
    def _spike(c, q):
        """one chain tick per brain tick at most, in the direction of the pending count; fires at half a tick pending (rounding, not flooring:
        flooring left the count half a tick behind on average)"""
        up = q >= 0.5; dn = q <= -0.5; c.tick(up, up | dn); return q - up + dn

    def step(self, o):
        al = o['alive']; dt = WD.DT; v = o['speed']; w = o.get('drive', v) if FEED == 'drive' else v   # FEED=drive: effort (the drive copy) into fatigue
        up = np.where(al, self.clock.step(), 0) if self.clock is not None else np.where(al, NS * dt / WD.STARVE, 0)   # clock: 1 tick per lap ~ 1 s
        ate = o.get('ate', np.zeros(self.W))
        self.qh += up - (np.where(al, self.meal.step(ate), 0) if self.meal is not None else self.nh * WD.EAT_E * ate)
        self.qf += np.where(al, NS * dt * WD.TIRE * w ** 2, 0) - np.where(al & (v < WD.STILL), NS * dt * WD.REST_F, 0)
        self.qh = self._spike(self.hc, self.qh)
        if self.fat is None: self.qf = self._spike(self.fc, self.qf)
        else:
            fu, fd = self.fat.step(v, w); fu &= al; fd &= al & ~fu; self.fc.tick(fu, fu | fd)
        return self.hc.level(), self.fc.level()


def bench(part, m, seed, T=400, B=32):
    """clamped random walks of the count: level RMSE vs count / NS"""
    rng = np.random.default_rng(1000 + seed); c = Counter(B, m, seed, part); n = np.zeros(B); err = []
    for t in range(T):
        r = rng.random(B); up = r < 0.3; dn = (r >= 0.3) & (r < 0.55); up &= n < NS; dn &= n > 0
        c.tick(up, up | dn); n += up; n -= dn; err.append(c.level() - n / NS)
    e = np.array(err); return dict(part=part, m=m, seed=seed, rmse=float(np.sqrt((e ** 2).mean())), worst=float(np.abs(e).max()), bias=float(e.mean()))


def meal_bench(m, seed, cmp, T=600, W=64, close=False):
    """down ticks of MealBurst per meal vs its target L + 2, meals spaced L + 15..80 ticks (close: 3..15 ticks, a second meal while
    the first is held). Returns mean, sd, share within +-4 of the target, false ticks before the first meal"""
    rng = np.random.default_rng(seed * 7 + int(m * 10)); M = MealBurst(W, m, seed, cmp=cmp); L = int(round(HNS * WD.EAT_E)) - 2; ate = np.zeros((W, T), np.float32)
    for b in range(W):
        t = int(rng.integers(20, 40))
        while t < T - 60: ate[b, t] = 1; t += int(rng.integers(3, 16)) if close and rng.random() < 0.5 else int(rng.integers(L + 15, L + 80))
    dn = np.stack([M.step(ate[:, t]) for t in range(T)], 1); per = []
    for b in range(W):
        on = np.nonzero(ate[b])[0]
        for i, t in enumerate(on): per.append(dn[b, t:on[i + 1] if i + 1 < len(on) else T].sum())
    per = np.array(per, float); first = int(np.nonzero(ate[0])[0][0])
    return dict(m=m, seed=seed, cmp=cmp, close=close, target=L + 2, meals=len(per), mean=round(per.mean(), 2), sd=round(per.std(), 2),
                within4=round(float((np.abs(per - L - 2) <= 4).mean()), 3), false_early=round(float(dn[:, :first].sum() / W), 2),
                total_vs_target=round(float(dn.sum() / (ate.sum() * (L + 2))), 3))


if __name__ == '__main__' and sys.argv[1:] == ['fatigue']:   # python decide/integrator.py fatigue -> decide/results/fatigue_ticks.json
    out = []
    for k in (0, 1, 2):
        for m in (0.5, 1.0, 2.0, 3.0):
            r = fatigue_bench(m, k); out.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True); json.dump(out, open(os.path.join(HERE, 'results', f'fatigue_ticks{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
elif __name__ == '__main__' and sys.argv[1:] == ['prescaler']:   # -> decide/results/fatigue_prescaler.json
    out = [prescaler_bench(m, k) for m in (0.5, 1.0, 2.0, 3.0) for k in (0, 1, 2)]
    for r in out: print(json.dumps(r))
    json.dump(out, open(os.path.join(HERE, 'results', 'fatigue_prescaler.json'), 'w'), indent=1)
elif __name__ == '__main__' and sys.argv[1:] == ['meal']:      # python decide/integrator.py meal -> decide/results/meal_burst.json
    out = []
    for close in (False, True):
        for k in (1, 2, 3):
            for m in (0.5, 1.0, 2.0, 3.0):
                r = meal_bench(m, k, f'compare_g4_avg_s{k}', close=close); out.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True); json.dump(out, open(os.path.join(HERE, 'results', 'meal_burst.json'), 'w'), indent=1)
elif __name__ == '__main__':
    out = []
    for part in os.environ.get('PARTS', 'relay_avg_s3,' + IPART).split(','):
        for m in [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]:
            for s in range(1 if m == 1 else 3):
                r = bench(part, m, s); out.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'results', f'integrator_bench{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
