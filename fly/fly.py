"""The fruit fly from parts (log 2026-12-08 23:32). Flight world = walk/flight.py (stroke-averaged wing forces, fruit-fly constants).
Brain = a board of copies of ONE trained part, the arrow adder (fly/sumcell.py, shelf sum_avg_s*), with half-turn seams for differences,
plus the shelf's mirror-paired bearing eye (vision/runs/chi_mirpair_s*) on two rings of ommatidia. Senses and the wing hinge are hand-written
physics (as the bug's eyes and legs' joints are). All arrows are in the HEADING frame (the body's frame turned back by its pitch and roll).

  senses   eyeH  horizontal ring of 12 ommatidia (bearing eye) -> arrow toward the fruit (x ahead, y left)
           eyeV  sagittal ring of 12 (same eye part)            -> arrow (ahead, up): its y says whether the fruit is above or below
           tilt  ocelli: body up axis (x = nose-down tilt / pitch, y = -roll)
           halt  halteres: the tilt arrow's rate (pitch rate, -roll rate); yaw rate r
           flow  ventral optic flow: horizontal velocity; vz vertical flow
  board    lean   = sum(GE eyeH,  -GF flow)         desired tilt: fly toward the fruit at about GE/GF m/s
           level  = sum(lean,     -tilt)            tilt error
           steady = sum(level,    -GH halt)         torque command (the halteres' fast path joins last, one tick from the wings)
           climb  = sum((GZ eyeV_y, 0), -(GV vz, 0))  lift command
           turn   = sum((GY eyeH_y, 0), -(GR r, 0))   yaw command
  hinge    pitch: mean stroke position phi0 = -KP steady_x; roll: stroke L/R = phi (1 -/+ dr), dr = -KR steady_y;
           (the wings have huge authority over a 1 mg body: 1 unit of dr spins it at ~7,000 rad/s against the flapping damping, so the
           hinge gains are small; with the hand controller's gains (0.9, 0.03) any 1 ms delay chatters. Gains set for a ~20 ms attitude loop)
           lift: phi = PHI_HOVER sqrt((1 + KZ climb) / cos(tilt)); yaw = KY turn
  ADDER=exact  the same board with exact sums (a + b, one tick late), so losses split into part precision and board design
  ADDER=hand   walk/flight.py's hand controller with perfect senses (no board)
Task: fruit appears at random places in the 0.5 m room (height 0.08-0.40 m, 8 cm from the walls); a fruit is eaten within 2 cm; the next
appears. Score per 20 s world: fruit eaten, crashes (floor or tilt > 80 deg; the fly restarts hovering where it fell, 0.5 s penalty).
  python fly/fly.py eval    -> fly/results/fly_eval<TAG>.json (ADDERS, SEEDS, MS, WORLDS)"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'walk'), os.path.join(ROOT, 'vision'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
os.environ.setdefault('DERIV', '0')
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import flight as FL, density as DN, lib
import eye as E, stack as SK
DN.KEEP_HEAR = False
G = FL.G; DT = FL.DT; SUB = int(os.environ.get('SUB', '2'))                     # physics steps per brain tick (2 x 0.5 ms = 1 ms)
GUST = float(os.environ.get('GUST', '0'))                                       # gusts: random pushes of GUST x weight, new every 0.3 s on average (walk/flight.py)
SOFT = 0.05                                                                     # a soft landing: reach the fruit slower than 5 cm/s
NOM = 12; ROOM = 0.5; EAT = 0.02; FR = 0.012                                    # ommatidia per ring; room; eating distance; fruit radius
W = dict(GE=float(os.environ.get('GE', '0.37')), GF=float(os.environ.get('GF', '1.2')), GH=float(os.environ.get('GH', '0.04')),
         KP=float(os.environ.get('KP', '0.1')), KR=float(os.environ.get('KR', '0.022')), GZ=float(os.environ.get('GZ', '0.5')), GV=float(os.environ.get('GV', '0.6')),
         KZ=float(os.environ.get('KZ', '0.6')), GY=float(os.environ.get('GY', '0.5')), GR=float(os.environ.get('GR', '0.02')), KY=float(os.environ.get('KY', '1.0')))
if os.environ.get('GAINS'): W.update(json.load(open(os.environ['GAINS']))['gains'])           # school 3's wiring gains (fly/gainschool.py)


# ------------------------------------------------------------------ senses
def heading(Rm):
    yaw = math.atan2(Rm[1, 0], Rm[0, 0]); c, s = math.cos(yaw), math.sin(yaw); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]]), yaw   # world -> heading


def ring_dirs(n, plane):
    ph = 2 * np.pi * np.arange(n) / n
    if plane == 'h': return np.stack([np.cos(ph), np.sin(ph), 0 * ph], 1)       # ahead, left
    return np.stack([np.cos(ph), 0 * ph, np.sin(ph)], 1)                         # ahead, up (sagittal)




def ring_brightness(u, dist, plane, *, radius=FR, contrast=0.6):
    """brightness per eye column for a fruit in body direction u (unit) at distance dist. Each column pools a strip of facets across the
    ring's plane (out to 75 deg from it), so a column sees the fruit's direction projected onto the ring: a soft blob of width = acceptance
    angle (half the spacing) + the fruit's angular size, as vision/bearing.py's scenes; contrast 0.6 on a dim floor 0.05. (A ring of single
    facets misses a fruit 40 deg above it.)"""
    a, c, off = (u[0], u[1], u[2]) if plane == 'h' else (u[0], u[2], u[1])
    az = math.atan2(c, a); out = math.asin(np.clip(off, -1, 1)); ph = 2 * np.pi * np.arange(NOM) / NOM
    dd = np.remainder(ph - az + np.pi, 2 * np.pi) - np.pi; acc = 0.5 * 2 * np.pi / NOM; size = np.arctan(radius / dist)
    vis = 1.0 if abs(out) < np.deg2rad(75) else 0.0
    return 0.05 + contrast * vis * np.exp(-dd ** 2 / (2 * (acc ** 2 + size ** 2)))


def ommatidia(fly, fruit, plane):
    d = fruit - fly.p; dist = np.linalg.norm(d) + 1e-9; return ring_brightness(fly.Rm.T @ (d / dist), dist, plane)


def loom_input(bh, bv):
    """the looming sense written to the loom cell's field: each ring's mean brightness, adapted to the far-away level (photoreceptors
    adapt to the background) and amplified: 12 (mean - 0.114), clipped to [0, 1.2]. A near fruit is wide, so the whole ring brightens:
    0 far, 0.06 at 10 cm, 0.18 at 6 cm, 0.36 at 4 cm, 0.96 at 2 cm (log 2026-12-09: the raw mean, 0.19-0.24 between 40 and 6 cm, was too
    flat for the loom school)"""
    f = lambda b: float(np.clip(12 * (np.mean(b) - 0.114), 0, 1.2))
    return np.array([f(bh), f(bv)])


D_NEAR, D_FAR = float(os.environ.get('D_NEAR', '0.01')), float(os.environ.get('D_FAR', '0.10'))


def brake_teacher(dist):
    """g = how much of the cruise speed to keep: 1 beyond D_FAR (10 cm), 0 at D_NEAR (1 cm), a ramp between. With the exact brake a
    6 cm ramp still hit the fruit at 14-15 cm/s (attitude lag); 10 cm lands most contacts under 5 cm/s"""
    return float(np.clip((dist - D_NEAR) / (D_FAR - D_NEAR), 0, 1))


FLOW = os.environ.get('FLOW', 'perfect')   # vision ladder rung 6 (Director, 12-13): what the board's flow sense is
H0 = 0.15                                   # the height at which eye flow (rad/s) x H0 reads as m/s


def flow_sense(v, wb, fly):
    """FLOW=perfect: the true horizontal velocity (hand sense, as before). FLOW=eye: a downward-looking eye's optic flow, in m/s at H0:
    translation v_xy H0 / h plus the flow of the fly's OWN rotation (pitch and roll rates move the floor image by omega x H0 whatever
    the height). FLOW=eye_halt: eye flow minus the rotation the halteres measure (a sense: the exact rotational part removed).
    FLOW=eye_copy: eye flow minus the rotation a forward cell predicts from the fly's own hinge commands (the efference copy)."""
    if FLOW == 'perfect': return v[:2]
    h = max(float(fly.p[2]), 0.02); rot = H0 * np.array([wb[1], -wb[0]])      # pitch rate -> fore-aft flow, roll rate -> sideways flow
    f = v[:2] * H0 / h + rot
    if FLOW == 'eye_halt': f = f - rot
    if FLOW == 'eye_copy': f = f - H0 * COPY.predict()
    return f


class ExactCopy:
    """SCAFFOLD (rung 6, named): the fly's own rotation predicted from its own hinge commands by the true torque and damping law of
    walk/flight.py (an exact internal model; no senses, no gyroscopic term). Port: commands in, rotation (roll, pitch, yaw rates) out.
    Retire: a schooled forward cell (vision/efference.py recipe) that matches it in flight."""
    def __init__(self): self.w = np.zeros(3)
    def predict(self): return np.array([self.w[1], -self.w[0]])
    def update(self, u):
        LL, LR = FL.lift(u['phiL']), FL.lift(u['phiR'])
        tau = np.array([(LR - LL) * 0.6 * FL.R, -(LL + LR) * FL.R2 * FL.R * np.sin(u['phi0']), 0.1 * u['yaw'] * (LL + LR) * FL.R])
        for _ in range(SUB): self.w = self.w + (tau - FL.CROT * self.w) / FL.I * DT
    def reset(self): self.w[:] = 0


class FollowCopy:
    """rung 6 copy from a SHELF part (no new school): the fly's own rotation is its torque command through a 50 ms lag. The lag is the
    shelf FOLLOW cell (library/parts/follow_chain_avg_s<seed>: y += (x - y)/5 per tick, density-averaged), one per axis, clocked once
    every DIV = 10 brain ticks (a clock divider: 5 x 10 = 50 ms, the body's damping time) on the mean command of those ticks.
    SCAFFOLDS (named): the gains from command to steady rotation (KPITCH, KROLL: the body's torque law at hover, as ExactCopy) and the clock
    divider. Port: commands in, (pitch rate, -roll rate) out."""
    def __init__(self, seed, m=1.0, rng=None):
        name = os.environ.get('COPYPART', 'follow_chain_avg_s{seed}').format(seed=seed); rng = rng or np.random.default_rng(seed)
        self.exact = name == 'exact'                                                # control: the exact leak y += (x - y)/5 on the same clock and inputs
        if not self.exact: self.st = DN.DenseStrip([None, lib.load(name), lib.load(name)], m, True, rng); self.h = self.st.zeros(2)
        self.acc = np.zeros(2); self.n = 0; self.y = np.zeros(2); self.q = [np.zeros(2)] * CDELAY
        L0 = FL.lift(FL.PHI_HOVER); dl = (FL.lift(FL.PHI_HOVER * 1.01) - FL.lift(FL.PHI_HOVER * 0.99)) / 0.02
        self.k = np.array([-(2 * L0) * FL.R2 * FL.R / FL.CROT[1] * CSC[0], 2 * dl * 0.6 * FL.R / FL.CROT[0] * CSC[1]])   # rate per unit of (phi0, dr) input x CSC
    def predict(self): return CSCALE * np.array([self.k[0] * self.y[0], -self.k[1] * self.y[1]])   # CSCALE: readout size knob (scaffold test)
    @torch.no_grad()
    def update(self, u):
        dr = (u['phiR'] - u['phiL']) / max(u['phiR'] + u['phiL'], 1e-6)
        self.acc += np.array([np.sin(u['phi0']) / CSC[0], dr / CSC[1]]); self.n += 1
        if self.n < DIV: return
        x = np.clip(self.acc / self.n, -1, 1); self.acc[:] = 0; self.n = 0
        if self.exact:                                                              # control; CDELAY (clock ticks) and CGAIN mimic the cell's faults
            self.q.append(x); x = self.q.pop(0); self.y = self.y + (CGAIN * x - self.y) / (50 / DIV); return
        f = torch.tensor([[x[0], 0.0], [x[1], 0.0]], dtype=torch.float32)[:, None]
        self.h, ar = self.st.step(self.h, f); self.y = ar[:, 2, 0].numpy().astype(float)
    def reset(self):
        if not self.exact: self.h = self.st.zeros(2)
        self.acc[:] = 0; self.n = 0; self.y[:] = 0; self.q = [np.zeros(2)] * CDELAY


DIV = int(os.environ.get('DIV', '10')); CSC = (float(os.environ.get('CSC_P', '0.04')), float(os.environ.get('CSC_R', '0.005')))   # input scales: the 99th percentile of |sin phi0| and |dr| in calm flight (0.031, 0.004)
COPYKIND = os.environ.get('COPY', 'exact'); CDELAY = int(os.environ.get('CDELAY', '0')); CGAIN = float(os.environ.get('CGAIN', '1')); CSCALE = float(os.environ.get('CSCALE', '1'))
COPY = None
if FLOW == 'eye_copy': COPY = ExactCopy() if COPYKIND == 'exact' else FollowCopy(int(os.environ.get('COPYSEED', '1')), float(os.environ.get('COPYM', '1')))


def senses(fly, fruit):
    Hh, yaw = heading(fly.Rm); up = Hh @ fly.Rm[:, 2]; v = Hh @ fly.v
    wb = fly.w                                                                   # body rates (roll, pitch, yaw)
    return dict(tilt=np.array([up[0], up[1]]), halt=np.array([wb[1], -wb[0]]), r=wb[2], flow=flow_sense(v, wb, fly), vz=v[2],
                bh=ommatidia(fly, fruit, 'h'), bv=ommatidia(fly, fruit, 'v'))


# ------------------------------------------------------------------ eye (shelf bearing eye, mirror pair, stepped one tick at a time)
class Eye:
    def __init__(self, seed, m=1.0, rng=None):
        p = E.load(f'chi_mirpair_s{seed}', seed); self.S = SK.Stack([p], NOM, m, rng or np.random.default_rng(seed), jitter=(m != 1)); self.mi = E.mirror_idx(NOM)
        self.h = torch.zeros(2, self.S.n); self.ph = E.phis(NOM); self.gain = 1.0
        if int(os.environ.get('EYECAL', '0')): self.calibrate()

    @torch.no_grad()
    def calibrate(self):
        """EYECAL=1 (library/calib.py idea, port spec): the bearing eye's arrow should be a UNIT arrow. Show this eye (its own cloud) a fruit
        at 24 bearings and 3 distances in the ring's plane, held 80 ticks, and divide its output by the mean arrow length. No teacher,
        no training: one scalar per eye."""
        L = []
        for dist in (0.05, 0.15, 0.3):
            for k in range(24):
                a = 2 * np.pi * k / 24; b = ring_brightness(np.array([np.cos(a), np.sin(a), 0.0]), dist, 'h'); self.h.zero_()
                for _ in range(80): o = self.step(b)
                L.append(np.linalg.norm(o))
        self.gain = 1.0 / max(1e-3, float(np.mean(L))); self.h.zero_()

    @torch.no_grad()
    def step(self, b):
        x = torch.tensor(b, dtype=torch.float32); x = torch.stack([x, x[self.mi]], 0)        # the ring and its mirror image
        S = self.S; drive = (x[:, S.col][..., None] * S.gin).sum(-1) + S.bias
        self.h = (1 - E.W2.ALPHA) * self.h + E.W2.ALPHA * torch.tanh(S.A * self.h + self.h @ S.W.T + drive)
        o = S.readout(self.h)[:, 0]; o = 0.5 * (o[0] + o[1][self.mi]); return self.gain * E.arrow(o).numpy()


class PerfectEye:
    """control: the true bearing as a unit arrow (what the trained eye is schooled to give)"""
    def __init__(self, plane): self.plane = plane
    def step_true(self, fly, fruit):
        d = fly.Rm.T @ (fruit - fly.p)
        a = np.array([d[0], d[1]]) if self.plane == 'h' else np.array([d[0], d[2]]); return a / (np.linalg.norm(a) + 1e-9)


# ------------------------------------------------------------------ adders
class Adders:
    """n copies of one sum part (density m, own jitter draw each), run together; inputs [n, 2] arrows a, b -> outputs [n, 2] (one tick late)"""
    def __init__(self, part, n, m=1.0, rng=None):
        rng = rng or np.random.default_rng(0); cal = os.environ.get('CALIB')          # CALIB=avg+probe: library/calib.py self-calibration (no retraining)
        import fieldpart as FPT
        if isinstance(part, FPT.FieldPart): self.st = [FPT.CloudStrip([None, part, None], m, rng) for _ in range(n)]   # field part (log 2026-12-09 low density)
        elif cal:
            import calib as CB; self.st = [CB.CalibStrip([None, part, None], m, rng, cal) for _ in range(n)]
        else: self.st = [DN.DenseStrip([None, part, None], m, True, rng) for _ in range(n)]
        self.h = [s.zeros(1) for s in self.st]; self.out = np.zeros((n, 2))
    @torch.no_grad()
    def step(self, a, b):
        res = np.zeros_like(self.out)
        for i, s in enumerate(self.st):
            f = torch.tensor(np.stack([a[i], b[i]]), dtype=torch.float32)[None]; self.h[i], ar = s.step(self.h[i], f); res[i] = ar[0, 1].numpy()
        self.out = res; return res


class ExactAdders:
    def __init__(self, n): self.out = np.zeros((n, 2))
    def step(self, a, b): o = self.out.copy(); self.out = np.asarray(a) + np.asarray(b); return self.out


# ------------------------------------------------------------------ the brain
LEAN, LEVEL, STEADY, CLIMB, TURN = range(5)


def turn(v, u):
    """port.turn with a control arrow: v turned by the angle of u (the twist join)"""
    ph = math.atan2(u[1], u[0]); c, s_ = math.cos(ph), math.sin(ph); return np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1]])


class Cell:
    """a shelf cell [F, P, P] on the field port (density m, averaged links); step(field arrow) -> slice 1's whole arrow"""
    def __init__(self, part, m=1.0, rng=None):
        self.st = DN.DenseStrip([None, part, part], m, True, rng or np.random.default_rng(0)); self.h = self.st.zeros(1)
    @torch.no_grad()
    def step(self, f):
        self.h, ar = self.st.step(self.h, torch.tensor(np.asarray(f), dtype=torch.float32)[None, None]); return ar[0, 1].numpy().astype(float)


class Brake:
    """the landing skill (log 2026-12-09 00:20): loom cell (school 2) -> g; shelf number-to-angle cell -> control arrow u at arccos g;
    two twist joins (+phi, and -phi = the control mirrored) into one more arrow adder: R(+phi) v + R(-phi) v = 2 g v, the eye arrow
    scaled by g. kind 'part' = trained parts; 'exact' = g from the true distance, exact arrow, exact sum (same ticks)."""
    def __init__(self, kind, seed, m=1.0, rng=None):
        self.kind = kind; self.g, self.u, self.out = 1.0, np.array([1.0, 0.0]), np.zeros(2); self.dist = 1.0
        if kind == 'part':
            self.loom = Cell(lib.load(f'loom_avg_s{seed}'), m, rng); self.nang = Cell(lib.load(os.environ.get('NANGLE', 'nangle_avg3x_s2')), m, rng)
            self.add = Adders(lib.load(f'sum_avg_s{seed}'), 1, m, rng)
    def step(self, s, eh, dist):
        g0, u0 = self.g, self.u; a, b = turn(eh, u0), turn(eh, np.array([u0[0], -u0[1]]))
        if self.kind == 'part':
            self.g = float(self.loom.step(loom_input(s['bh'], s['bv']))[0]); self.u = self.nang.step([np.clip(g0, -1, 1), 0.0]); self.out = self.add.step(a[None], b[None])[0]
        else:
            self.g = brake_teacher(self.dist); self.u = np.array([np.clip(g0, -1, 1), math.sqrt(max(0.0, 1 - min(1.0, g0 * g0)))]); self.out = a + b
        self.dist = dist
        return self.out




class Brain:
    def __init__(self, adders, eyeH, eyeV, brake=None):
        self.A, self.eH, self.eV, self.B = adders, eyeH, eyeV, brake; self.sc = np.zeros(2); self.o = np.zeros((5, 2)); self.eh = np.zeros(2); self.ev = np.zeros(2); self.trace = {}
    def __call__(self, fly, fruit):
        s = senses(fly, fruit); o = self.o                                        # o: every adder's arrow of the previous tick (the port lag)
        a = np.zeros((5, 2)); b = np.zeros((5, 2))
        eye_in = self.eh if self.B is None else 0.5 * self.sc                     # with the brake: the eye arrow scaled by g (2 g v / 2)
        a[LEAN], b[LEAN] = W['GE'] * eye_in, -W['GF'] * s['flow']
        a[LEVEL], b[LEVEL] = o[LEAN], -s['tilt']
        a[STEADY], b[STEADY] = o[LEVEL], -W['GH'] * s['halt']
        a[CLIMB], b[CLIMB] = (W['GZ'] * self.ev[1], 0), (-W['GV'] * s['vz'], 0)
        if self.B is not None: a[CLIMB] = turn(a[CLIMB], self.B.u)                # one twist: x = g x eye-up
        a[TURN], b[TURN] = (W['GY'] * self.eh[1], 0), (-W['GR'] * s['r'], 0)
        self.o = self.A.step(a, b)
        if self.B is not None: self.sc = self.B.step(s, self.eh, float(np.linalg.norm(fruit - fly.p))).copy()
        if isinstance(self.eH, PerfectEye): self.eh, self.ev = self.eH.step_true(fly, fruit), self.eV.step_true(fly, fruit)
        else: self.eh, self.ev = self.eH.step(s['bh']), self.eV.step(s['bv'])
        o = self.o; cz = max(float(np.dot(fly.Rm[:, 2], [0, 0, 1])), 0.3)
        phi = FL.PHI_HOVER * math.sqrt(max(1 + W['KZ'] * o[CLIMB, 0], 0) / cz); dr = -W['KR'] * o[STEADY, 1]
        self.trace = dict(lean=o[LEAN].copy(), steady=o[STEADY].copy(), climb=float(o[CLIMB, 0]), turn=float(o[TURN, 0]), eh=self.eh.copy(), ev=self.ev.copy(), g=self.B.g if self.B else 1.0)
        u = dict(phiL=float(np.clip(phi * (1 - dr), 0, 3.0)), phiR=float(np.clip(phi * (1 + dr), 0, 3.0)),
                 phi0=float(np.clip(-W['KP'] * o[STEADY, 0], -0.6, 0.6)), yaw=float(np.clip(W['KY'] * o[TURN, 0], -1, 1)))
        if COPY is not None: COPY.update(u)
        return u


class Hand:
    """walk/flight.py's hand controller with perfect senses, retargeted to the fruit"""
    def __init__(self): self.c = FL.HoverController((0, 0, 0), ka=float(os.environ.get('HKA', '0.05')), kw=float(os.environ.get('HKW', '0.002'))); self.trace = {}
    def __call__(self, fly, fruit): self.c.target = np.array(fruit); return self.c(fly)


def new_fruit(rng): return np.array([rng.uniform(0.08, ROOM - 0.08), rng.uniform(0.08, ROOM - 0.08), rng.uniform(0.08, 0.40)])


def world(brain, seed, secs=20.0, record=0):
    rng = np.random.default_rng(seed); fly = FL.Fly((rng.uniform(0.1, 0.4), rng.uniform(0.1, 0.4), 0.15), seed)
    if COPY is not None: COPY.reset()
    fly.Rm = FL.rot(np.array([0, 0, rng.uniform(-np.pi, np.pi)])); fruit = new_fruit(rng); eaten, crashes, tr, u, k = 0, 0, [], None, 0
    pause = 0; dists = []; speeds = []
    while fly.t < secs:
        if k % SUB == 0: u = brain(fly, fruit) if pause <= 0 else dict(phiL=FL.PHI_HOVER, phiR=FL.PHI_HOVER, phi0=0.0, yaw=0.0)
        fly.step(u, GUST); k += 1; pause -= 1
        if record and k % record == 0: tr.append(dict(t=round(fly.t, 4), p=fly.p.round(4).tolist(), R=fly.Rm.round(3).tolist(), u={a: round(b, 3) for a, b in u.items()},
                                                    fruit=fruit.round(3).tolist(), eaten=eaten, b={a: np.round(v, 3).tolist() for a, v in getattr(brain, 'trace', {}).items()}))
        if np.linalg.norm(fly.p - fruit) < EAT: eaten += 1; speeds.append(float(np.linalg.norm(fly.v))); fruit = new_fruit(rng)
        tilt = math.acos(np.clip(fly.Rm[2, 2], -1, 1))
        if fly.p[2] <= 0 or tilt > np.deg2rad(80) or np.any(fly.p < -0.02) or np.any(fly.p > ROOM + 0.02):
            crashes += 1; fly.p = np.clip(fly.p, 0.05, ROOM - 0.05); fly.p[2] = max(fly.p[2], 0.1); fly.v[:] = 0; fly.w[:] = 0
            fly.Rm = FL.rot(np.array([0, 0, heading(fly.Rm)[1]])); pause = int(0.5 / DT)
            if COPY is not None: COPY.reset()
        if k % 200 == 0: dists.append(float(np.linalg.norm(fly.p - fruit)))
    return dict(eaten=eaten, crashes=crashes, mean_dist_cm=round(100 * float(np.mean(dists)), 2), soft=int(sum(v < SOFT for v in speeds)),
                contact_cm_s=round(100 * float(np.mean(speeds)), 1) if speeds else None), tr


class NormEye:
    """NORM=1 (log 2026-12-09, normalizer school): the eye's arrow goes through a shelf normalizer cell (fly/normcell.py, NORM_PART
    'norm_avg_s{seed}') before the board: same direction, about unit length, one more port tick."""
    def __init__(self, eye, part, m, rng): self.e, self.c = eye, Cell(part, m, rng)
    def step(self, b): return self.c.step(self.e.step(b))


def load_sum(seed):
    """SUMPART (default sum_avg_s{seed}); a field part (fsum_L1H3_s{seed}, library/fieldpart.py) runs at any density without deleting neurons"""
    name = os.environ.get('SUMPART', 'sum_avg_s{seed}').format(seed=seed)
    if lib.meta(name).get('field'):
        import fieldpart as FPT; return FPT.load(name)
    return lib.load(name)


def make(adder, seed, m=1.0, eye='part', rng_seed=0, brake=None):
    if adder == 'hand': return Hand()
    rng = np.random.default_rng(1000 + rng_seed)
    eH, eV = (PerfectEye('h'), PerfectEye('v')) if eye == 'perfect' else (Eye(seed, m, rng), Eye(seed, m, rng))
    if int(os.environ.get('NORM', '0')) and eye != 'perfect':
        npart = lib.load(os.environ.get('NORM_PART', 'norm_avg_s{seed}').format(seed=seed)); eH, eV = NormEye(eH, npart, m, rng), NormEye(eV, npart, m, rng)
    A = ExactAdders(5) if adder == 'exact' else Adders(load_sum(seed), 5, m, rng)
    return Brain(A, eH, eV, Brake(brake, seed, m, rng) if brake else None)


def evaluate():
    ADD = os.environ.get('ADDERS', 'hand,exact,part').split(','); BRK = os.environ.get('BRAKE') or None; SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]
    MS = [float(v) for v in os.environ.get('MS', '1').split(',')]; NW = int(os.environ.get('WORLDS', '10')); EYE = os.environ.get('EYE', 'part')
    SECS = float(os.environ.get('SECS', '20')); rows = []; t0 = time.time()
    for adder in ADD:
        for seed in (SEEDS if adder != 'hand' else [0]):
            for m in (MS if adder == 'part' or (adder == 'exact' and EYE == 'part') else [1.0]):
                for wd in range(NW):
                    r, _ = world(make(adder, seed, m, EYE, wd, BRK), 500 + wd, SECS); rows.append(dict(adder=adder, eye=EYE, brake=BRK, seed=seed, m=m, world=wd, gust=GUST, **r))
                    print(json.dumps(rows[-1]), f'{time.time() - t0:.0f}s', flush=True)
    out = f'{HERE}/results/fly_eval{os.environ.get("TAG", "")}.json'; json.dump(dict(W=W, secs=SECS, rows=rows), open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'eval': evaluate()
