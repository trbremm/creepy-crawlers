"""Boards for the meadow (decide/meadow.py): how a bug picks between FORAGE, FLEE and REST (log 2026-12-09, decision volume).

Every board has the same senses, from the shelf:
  food eye    mirror-paired bearing eye chi_mirpair_s<k> (vision/), N 24, on the food ring   -> arrow v_f (x GEYE)
  danger eye  the same eye part on the spider ring                                          -> arrow v_d (x GEYE)
  fear        shelf hold cell hold_d97_avg_s<k> (library/commit.py), mirror pair, on |v_d|    -> held danger (a slow drive)
and the same skills (arrows in the body frame):
  forage  v_F = v_f + (EXPLORE, 0)           (go to the food you see, else walk on)
  flee    v_X = -v_d                          (a half-turn seam on the danger arrow)
  rest    speed command 1 - g_rest
SCAFFOLDS (hand-written stand-ins for parts that do not exist yet; each enters through the selector's port and can be swapped for a part):
  hunger  1 - energy                          (later: a drive part, e.g. a slow integrator of time since food)
  fatigue the body's fatigue                  (later: a drive part integrating effort)
  held    frozen comparator with feedback by default. Fitted references and gain, supplied zero start.
  DRIVES=chain swaps hunger and fatigue for two up/down chain integrators (decide/integrator.py, library/twoway.py) fed by senses
Boards (ARM):
  blend   the board as bugs have it today: arrows summed (v_F + v_X), full speed, no choice
  hand    the selector's teacher (a hand rule) gates the skills exactly
  sel:<name>         trained selector part (library/parts/<name>), exact gating; <name> = flee_part+rest_part: two gate cells (x each)
  sel:<name>:shelf   trained selector + gating by shape and shelf parts only: g -> number-to-angle cell -> two opposite twist joins ->
                     arrow adders: v = v_F + g_flee (v_X - v_F) (as the fly's brake, log 2026-12-09 00:20)
The SELECTOR PORT (the new part): cell [F(hunger, fatigue), P, F(fear, held)]; slice 1's arrow = (g_flee, g_rest), one tick late."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'library'), os.path.join(ROOT, 'vision'), os.path.join(ROOT, 'bug'), os.path.join(ROOT, 'hopper')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import density as DN, lib, port as PT
DN.KEEP_HEAR = False
import meadow as WD
GEYE, EXPLORE, LATCH_ON, LATCH_OFF, GSH = 9.0, 0.3, 0.75, 0.15, 0.3
SUBG = int(os.environ.get('SUBG', '1'))
LAY, OUT = ['F', 'P', 'F'], 1


def sig(x): return 1.0 / (1.0 + np.exp(-x))


def teacher(hunger, fatigue, fear, held):
    """the hand selector (scaffold teacher): sums inside a squashing function, which a volume does well (SCHOOLS.md item 13)
    g_flee: flee when afraid, less readily when hungry; g_rest: rest when tired (or still recovering), not when hungry or afraid"""
    gf = sig(12 * (fear - 0.2 - 0.35 * hunger))
    gr = sig(10 * (fatigue + 0.5 * held - 1.0 * hunger - 2.0 * fear - 0.4))      # constants picked from 6 variants on worlds 5000-5063 (log)
    return gf, gr


class Latch:
    """memory SCAFFOLD: the rest latch (hysteresis on fatigue)"""
    def __init__(self, W): self.v = np.zeros(W)
    def step(self, fatigue):
        self.v = np.where(fatigue > LATCH_ON, 1.0, np.where(fatigue < LATCH_OFF, 0.0, self.v)); return self.v


class BitLatch:
    """the memory thread's trained ring memory bit (library/parts/bit_ring_b4_s2, memory/bitschool.py; PR 72) in the latch's place, no
    retraining anywhere: a ring of NBIT part slices + one write field slice, mirror pair. Write c = +1 while fatigue > LATCH_ON, -1 while
    fatigue < LATCH_OFF (and for 3 ticks at power-on), 0 otherwise: the set/reset comparators stay hand-written. held = (x / 0.8 + 1) / 2."""
    def __init__(self, W, m=1.0, rng=None, name='bit_ring_b4_s2', n=4):
        p = lib.load(name); self.W = W; self.t = 0
        self.st = DN.DenseStrip([None] + [p] * n, m, True, rng or np.random.default_rng(0), loop=True); self.h = self.st.zeros(2 * W); self.v = np.zeros(W)
    def comparators(self, fatigue): return np.where(fatigue > LATCH_ON, 1.0, np.where(fatigue < LATCH_OFF, -1.0, 0.0))   # hand set/reset
    @torch.no_grad()
    def step(self, fatigue):
        c = self.comparators(fatigue) if self.t >= 3 else -np.ones(self.W); self.t += 1
        f = torch.tensor(np.stack([c, np.zeros(self.W)], 1), dtype=torch.float32)[:, None]
        self.h, ar = self.st.step(self.h, torch.cat([f, f * torch.tensor([-1.0, 1.0])], 0)); x = ar[:, 1:, 0].mean(1)
        x = 0.5 * (x[:self.W] - x[self.W:]).numpy(); out = self.v; self.v = np.clip((x / 0.8 + 1) / 2, 0, 1); return out      # one tick late (the port)


class WindowLatch(BitLatch):
    """the ring bit with TRAINED set/reset comparators: a window cell (decide/latch_school.py, library/parts/<name>) reads fatigue on its
    field slice and writes c = arrow x of its out slice into the bit (log 2026-12-12 21:34). Only the 3-tick power-on reset stays hand."""
    def __init__(self, W, m=1.0, rng=None, name='window_avg_s1'):
        super().__init__(W, m, rng); self.cell = Cell(name, W, m, rng); self.gin = lib.meta(name)['port'].get('gain', 1.0)
    def comparators(self, fatigue):     # the cell's arrow answers fatigue one tick late per part slice (the port lag)
        return self.cell.step(np.stack([self.gin * fatigue, np.zeros(self.W)], 1)[:, None])[:, 0]


class CompareLatch(BitLatch):
    """the ring bit with set/reset writes from two copies of one trained COMPARE part (library/compare_school.py, library/parts/<name>):
    c = (s(fatigue, LATCH_ON) + s(fatigue, LATCH_OFF)) / 2, s = sign(a - b) one tick late. The thresholds are wiring constants; the two arrows
    add in the bit's write field. Only the 3-tick power-on reset stays hand (log 2026-12-12 21:34)."""
    def __init__(self, W, m=1.0, rng=None, name='compare_g4_avg_s1', part=None, gin=None):
        import compare_school as CS
        super().__init__(W, m, rng); p = lib.load(name) if part is None else part; g = lib.meta(name)['port']['gain'] if gin is None else gin
        self.on, self.off = CS.Comparator(p, W, m, rng, g), CS.Comparator(p, W, m, rng, g)
        self.ton, self.toff = np.full(W, LATCH_ON), np.full(W, LATCH_OFF)
    def comparators(self, fatigue): return 0.5 * (self.on.step(fatigue, self.ton) + self.off.step(fatigue, self.toff))


class FeedbackLatch:
    """One frozen comparator mirrored across input order. Feedback supplies hysteresis.

    The native arrow answers one substep late. Hold both fields for two
    substeps. Opposite orders cancel the cell's bias at equal levels.
    The rest school fits both references and the residual gain. The
    original feedback:<part> comparison retains its supplied values.
    Sub-float32 differences can still disappear.
    """
    def __init__(self, W, m, rng, name, readout=None):
        import compare_school as CS
        self.v = np.zeros(W)
        self.cell = CS.Comparator(lib.load(name), 2 * W, m, rng, lib.meta(name)['port']['gain'])
        if readout is None:  # explicit legacy feedback comparison
            self.on, self.off, self.gain = LATCH_ON, LATCH_OFF, 2**20
        else:
            self.on, self.off, self.gain = readout

    def contrast(self, fatigue, ref):
        a, b = np.concatenate((fatigue, ref)), np.concatenate((ref, fatigue))
        self.cell.h.zero_()  # Fresh stateless comparisons. Only the returned arrow recirculates.
        self.cell.step(a, b)
        left, right = np.split(self.cell.step(a, b), 2)
        return left - right

    def step(self, fatigue):
        ref = self.on + (self.off - self.on) * self.v
        self.v = np.clip(self.v + self.gain * self.contrast(fatigue, ref), 0, 1)
        return self.v


class NoLatch:
    """control: held = 0 always (does the latch do any work in this world?)"""
    def __init__(self, W): self.v = np.zeros(W)
    def step(self, fatigue): return self.v


class Eyes:
    """CAL=1 (default): a calibration probe, no training. Away from 1x the shelf eye gives an arrow on an EMPTY scene (up to 0.55 x GEYE at
    2x, forward or back: the eye was schooled for bearing, not for silence); on the danger ring that reads as a spider that is always there.
    At build time each eye looks at an empty scene for 40 ticks; its resting arrow is then subtracted (a constant through a half-turn seam)."""
    def __init__(self, W, seed=1, m=1.0, rng=None, exact=False, cal=True):
        import peer as P
        self.exact = exact; self.off = np.zeros((2, 2))
        if not exact:
            self.f, self.d = P.EyeB(seed, W, m, rng), P.EyeB(seed, W, m, rng)
            if cal:
                for i, src in enumerate((self.f, self.d)):  # each eye's own built volume (own jitter draw)
                    e = P.EyeB(seed, 1, 1.0); e.S = src.S; e.h = torch.zeros(2, e.S.n)
                    for _ in range(40): a = e.step(np.full((1, WD.N), 0.05))
                    self.off[i] = a.numpy()[0] * GEYE
    def step(self, o):
        if self.exact:                                             # stand-in: arrow from the brightest column (direction) and its contrast
            out = []
            for b in (o['food_eye'], o['spider_eye']):
                ph = 2 * np.pi * np.arange(WD.N) / WD.N; k = b.argmax(1); c = (b.max(1) - 0.05) / 0.6
                out.append(0.11 * c[:, None] ** 1.5 * np.stack([np.cos(ph[k]), np.sin(ph[k])], 1))
            return out[0] * GEYE, out[1] * GEYE
        return self.f.step(o['food_eye']).numpy() * GEYE - self.off[0], self.d.step(o['spider_eye']).numpy() * GEYE - self.off[1]


class Cell:
    """a field-port cell run on W copies at density m (averaged links); pair=True: mirror pair (g(f) - g(mirror f)) / 2"""
    def __init__(self, name, W, m=1.0, rng=None, pair=False, part=None):
        meta = lib.meta(name) if name else dict(port=dict(slots=LAY, out_slices=[OUT])); p = part if part is not None else lib.load(name)
        self.lay, self.outs = meta['port']['slots'], meta['port']['out_slices']; self.pair = pair; self.W = W
        self.st = DN.DenseStrip([None if s == 'F' else p for s in self.lay], m, True, rng or np.random.default_rng(0)); self.h = self.st.zeros(2 * W if pair else W)
    @torch.no_grad()
    def step(self, f):
        """f [W, nfield, 2] -> whole arrow of the first output slice [W, 2]"""
        f = torch.as_tensor(np.asarray(f), dtype=torch.float32)
        if self.pair: f = torch.cat([f, f * torch.tensor([-1.0, 1.0])], 0)
        self.h, ar = self.st.step(self.h, f); a = ar[:, self.outs[0]]
        if self.pair: a = 0.5 * (a[:self.W] - a[self.W:]) * torch.tensor([1.0, 0.0]) + 0.5 * (a[:self.W] + a[self.W:]) * torch.tensor([0.0, 1.0])
        return a.numpy().astype(float)


class GroupCell:
    """one cell per candidate, each on its own block of W / len(parts) worlds (for ES: all candidates in one meadow run)"""
    def __init__(self, parts, W, m, rng):
        self.n = W // len(parts); self.cells = [Cell(None, self.n, m, rng, part=p) for p in parts]
    def step(self, f):
        return np.concatenate([c.step(f[i * self.n:(i + 1) * self.n]) for i, c in enumerate(self.cells)], 0)


def rot(v, u):
    """twist join: v [W, 2] turned by the angle of the control arrow u [W, 2]"""
    ph = np.arctan2(u[:, 1], u[:, 0]); c, s = np.cos(ph), np.sin(ph); return np.stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1]], 1)


def make_latch(kind, W, m, rng):
    """LATCH=rest (default, fitted) | feedback:<part> (legacy) | hand (scaffold) | bit (ring bit, hand comparators) | cell:<part> (ring bit, trained window cell) | cmp:<part> (ring bit, two
    copies of a trained compare part) | none (control)"""
    if kind == 'rest':
        import json
        from pathlib import Path
        r = json.loads((Path(ROOT)/'erasure'/'rest'/'readout.json').read_text(encoding='utf8'))
        values = r['on'], r['off'], r['gain']
        if not (np.isfinite(values).all() and 0 <= r['off'] < r['on'] <= 1 and r['gain'] > 0):
            raise ValueError('invalid fitted rest readout')
        return FeedbackLatch(W, m, rng, r['part'], values)
    if kind.startswith('feedback:'): return FeedbackLatch(W, m, rng, kind.split(':', 1)[1])
    if kind == 'bit': return BitLatch(W, m, rng)
    if kind.startswith('cell:'): return WindowLatch(W, m, rng, kind.split(':', 1)[1])
    if kind.startswith('cmp:'): return CompareLatch(W, m, rng, kind.split(':', 1)[1])
    if kind == 'none': return NoLatch(W)
    if kind == 'hand': return Latch(W)
    raise ValueError(f'unknown fatigue latch: {kind}')


DEFAULT_LATCH = 'rest'


class Brain:
    def __init__(self, arm, seed=1, m=1.0, exact_eyes=False, hold='hold_d97_avg_s{k}', fear_gain=1.0, part=None):
        self.arm, self.seed, self.m, self.exact_eyes, self.hold_name, self.fear_gain, self.part = arm, seed, m, exact_eyes, hold.format(k=seed), fear_gain, part

    def reset(self, W):
        rng = np.random.default_rng(1000 + self.seed + int(10 * self.m)); self.W = W; self.rng = rng
        self.eyes = Eyes(W, self.seed, self.m, rng, self.exact_eyes, cal=int(os.environ.get('CAL', '1')))
        kind = os.environ.get('LATCH', DEFAULT_LATCH)
        # Keep the original hold cell and downstream jitter fixed when swapping this port.
        latch_rng = np.random.default_rng(451 + int(10 * self.m)) if kind == 'rest' or kind.startswith('feedback:') else rng
        self.latch = make_latch(kind, W, self.m, latch_rng)
        self.hold = Cell(self.hold_name, W, self.m, rng, pair=True) if self.hold_name != 'hand' else None; self.fear = np.zeros(W); self.hm = np.zeros(W)
        self.vf, self.vd = np.zeros((W, 2)), np.zeros((W, 2)); self.g = np.zeros((W, 2)); self.last = {}
        self.drives = None
        fp = (self.part or {}).get('fplast') if isinstance(self.part, dict) else None
        if fp is None and os.environ.get('FPLAST'):
            v = os.environ['FPLAST']; fp = [lib.meta(v)['rule'][k] for k in ('eta', 'lam', 'a', 'b', 'c')] if not v[0].isdigit() and not v[0] == '-' else [float(x) for x in v.split(',')]
        self.fplast = None if fp is None else np.broadcast_to(np.asarray(fp, float), (W, 5)).copy(); self.fs = np.zeros(W)
        if self.arm == 'dial':
            import dial as DL
            pl = self.part.get('plast') if self.part is not None else None
            self.dial = DL.Clockwork(W, self.m, self.seed, os.environ.get('DPART', DL.DPART)) if os.environ.get('HANDS', '1') == '2' else DL.Chooser(W, self.m, self.seed, os.environ.get('DPART', DL.DPART), plast=pl)
            self.head = np.zeros(W)
            k = np.array([float(x) for x in os.environ.get('URGE', '0.4,1,3,1,0.5,0.5').split(',')]) if self.part is None or 'urge' not in self.part else np.asarray(self.part['urge'], float)
            self.urge_k = np.broadcast_to(k, (W, 6)).copy()                     # [W, 6]: one urge set per world (ES runs candidates side by side)
        if os.environ.get('DRIVES', 'scaffold') == 'chain':                 # hunger and fatigue from decide/integrator.py (log 2026-12-09 13:54)
            import integrator as IG; self.drives = IG.Drives(W, self.m, self.seed, os.environ.get('IPART', IG.IPART))
        a = self.arm.split(':')
        self.sel = None
        if a[0] == 'sel':                                                   # one cell (g_flee, g_rest), or two gate cells 'flee_name+rest_name' (x each)
            names = a[1].split('+')
            if isinstance(self.part, dict) and 'groups' in self.part:        # ES: part = {'groups': [[flee part, rest part], ...]}
                G = self.part['groups']; self.sel = [GroupCell([g[j] for g in G], W, self.m, rng) for j in range(len(names))]
            else:
                parts = self.part if isinstance(self.part, (list, tuple)) else [self.part] * len(names)
                self.sel = [Cell(n if pp is None else None, W, self.m, rng, part=pp) for n, pp in zip(names, parts)]
        self.shelf = len(a) > 2 and a[2] == 'shelf'
        if self.shelf:
            sp = lib.load(os.environ.get('SUM', f'sum_avg_s{min(self.seed, 2)}'))
            self.nang = Cell(os.environ.get('NANGLE', 'nangle_avg3x_s2'), W, self.m, rng)
            self.add = [DN.DenseStrip([None, sp, None], self.m, True, rng) for _ in range(3)]; self.ha = [s.zeros(W) for s in self.add]
            self.ao = np.zeros((3, W, 2)); self.u = np.tile([1.0, 0.0], (W, 1))

    def _adder(self, i, a, b):
        with torch.no_grad():
            self.ha[i], ar = self.add[i].step(self.ha[i], torch.tensor(np.stack([a, b], 1), dtype=torch.float32))
        prev = self.ao[i].copy(); self.ao[i] = ar[:, 1].numpy(); return prev

    def step(self, o):
        W = self.W; vf, vd = self.vf, self.vd                                  # last tick's eye arrows (one tick per join)
        vF = vf + np.array([EXPLORE, 0.0]); vX = -vd
        hunger, fatigue = o['hunger'], o['fatigue']
        if self.drives is not None: hunger, fatigue = self.drives.step(o)     # DRIVES=chain: counted by the two-way chain integrator
        self.dr = (hunger, fatigue); held = self.latch.step(fatigue); fear = self.fear
        if self.arm == 'blend':
            arrow, speed = vF + vX, np.ones(W); gf = gr = np.full(W, np.nan)
        else:
            if self.arm == 'hand': gf, gr = teacher(hunger, fatigue, fear, held); gf0, gr0 = gf, gr
            elif self.arm == 'dial':                                           # the choice dial (decide/dial.py): urges pull a head on a ring
                k = self.urge_k.T; u = np.stack([k[0] + k[1] * hunger, k[2] * fear, k[3] * fatigue + k[4] * held - k[5] * hunger], 1)
                gf, gr, self.head = self.dial.step(np.clip(u, 0, None)); gf0, gr0 = gf, gr
            else:
                gf0, gr0 = self.g[:, 0], self.g[:, 1]
                f = np.stack([np.stack([hunger, fatigue], 1), np.stack([fear, held], 1)], 1)
                self.g = self.sel[0].step(f) if len(self.sel) == 1 else np.stack([c.step(f)[:, 0] for c in self.sel], 1); gf, gr = gf0, gr0
            if self.shelf:                                                     # v = v_F + g (v_X - v_F), every operation a shelf part or a join
                vF, vX = GSH * vF, GSH * vX                                    # wiring gain: the adders were schooled on arrows |a| <= 0.5 (at 1.0 they saturate; log)
                for _ in range(SUBG):                                          # SUBG sub-ticks per brain tick (inputs held): the chain's 4 joins of lag fit in one tick
                    D = self._adder(0, vX, -vF)                                # half-turn seam on v_F
                    u = self.u; G = self._adder(1, rot(D, u), rot(D, u * np.array([1.0, -1.0])))   # 2 g D
                    self.u = self.nang.step(np.stack([np.clip(gf0, -1, 1), np.zeros(W)], 1)[:, None])
                    arrow = self._adder(2, vF, 0.5 * G)
            else:
                arrow = vF + np.clip(gf, 0, 1)[:, None] * (vX - vF)
            speed = 1 - np.clip(gr, 0, 1)
        # senses for the next tick
        self.vf, self.vd = self.eyes.step(o)
        strength = np.clip(self.fear_gain * np.hypot(*self.vd.T), 0, 1.5)
        if self.fplast is not None:                                            # reflex-level habituation: a plastic eye -> fear link (neurons/plastic.py rule)
            P = self.fplast; pre = strength; post = np.clip(self.fear, 0, 1); strength = pre * (1 + np.tanh(self.fs))
            self.fs = (1 - P[:, 1]) * self.fs + P[:, 0] * (P[:, 2] * pre * post + P[:, 3] * pre + P[:, 4] * post)
        if self.hold is None: self.hm = np.maximum(strength, 0.97 * self.hm); self.fear = self.hm
        else: self.fear = np.clip(self.hold.step(np.stack([strength, np.zeros(W)], 1)[:, None])[:, 0], 0, 1.5)
        self.last = dict(gf=np.asarray(gf, float).copy(), gr=np.asarray(gr, float).copy(), fear=self.fear.copy(), held=held.copy())
        if self.arm == 'dial': self.last['head'] = self.head.copy()
        return arrow, speed
