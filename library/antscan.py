"""Antennae that pivot and scan (owner 12-08 23:11: "They should be able to pivot and scan"; LOG 2026-12-08 23:xx, design).

The failure it answers (LOG 2026-12-08 15:11): head-on into a wide pile of fallen wood, both fixed feelers touch, the antenna part asks for
a weak turn and the bug jams. Lessons applied:
  * scan: each feeler pivots at its base, swept by the bug's OWN walking clock (the shelf clock ring it already has; no new part);
  * where along: a feeler reports how far along it the first contact is (1 at the base, 0 at the tip or no touch), a fraction of its
    length, so the same part serves any feeler length (tested at 1.0, 1.5, 2.0 m);
  * read against the current angle: each feeler writes the arrow touch * (sin phi, cos phi) (lateral, forward; left > 0) into a field
    slice (the standard field port), so the part hears WHERE round the head the touch is, not just that one feeler touched;
  * mirror pair: the steer is g(x) - g(mirror x) of one cell g (as the bearing eye, vision/ MIRROR=1): no handedness by construction;
  * escape: the teacher commits to one turn at the first touch and holds it while the touch lasts (a latch), turning hard;
    the in-phase sweep makes the first touch of a head-on pile land off-centre, so the commitment has a side to pick.
  * averaged links + mixed-density school (owner rule, PR 42).

World: wood piles like the toy's island (fallen trees with side branches, branches with stubs), in the Python food arena (20 m disc).

  ARM=none|v3|hand_fixed_old|hand_fixed|hand_scan|cell python library/antscan.py arena   -> library/results/antscan/arena_<arm>.json
  SEED=1 python library/antscan.py record    -> training sequences from hand_scan days (library/results/antscan/rec.pt)
  SEED=1 python library/antscan.py school    -> library/parts/antscan_avg_s<seed>.{pt,json}
  python library/antscan.py density NAME     -> the cell against its teacher at 0.5x, 1x, 2x, 3x (jittered)
Env: SCAN (amplitude rad, 0.8; 0.4 in the first round), PHASE (inphase|mirror), FLEN (feeler length m, 1.5), MIXES, WORLDS, NS, PART (cell name), TRACK=1."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'bug'), os.path.join(HERE, '..', 'walk')):
    if p not in sys.path: sys.path.insert(0, p)
import port as PT, lib, compose as CP
import bug as BG, world as WD
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
OUT = os.path.join(HERE, 'results', 'antscan'); os.makedirs(OUT, exist_ok=True)
SCAN, PHASE, FLEN = float(os.environ.get('SCAN', '0.8')), os.environ.get('PHASE', 'inphase'), float(os.environ.get('FLEN', '1.5'))
BASE_ANG = 0.5                                     # feeler rest angle either side of the heading (as world.sense and the toy)
LAY, OUTS = ['F', 'F', 'P', 'P', 'F'], [2]         # fields: (steer in, 0), own (left) feeler arrow, other (right) feeler arrow


# ------------------------------------------------------------------ the wood-pile world
class WoodWorld(WD.World):
    """world.World with the post loops vectorised (hundreds of posts)"""
    def ground(self, p):
        ok = np.ones(len(p), bool)
        for x0, y0, x1, y1 in self.gaps: ok &= ~((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1))
        if len(self.posts):
            d2 = ((p[:, None, :] - self.posts[None, :, :2]) ** 2).sum(2); ok &= (d2 > self.posts[None, :, 2] ** 2).all(1)
        return ok

    def contact(self, p, rad=WD.BODY_R):
        depth = np.zeros(len(p)); nrm = np.zeros((len(p), 2))
        if not len(self.posts): return depth, nrm
        d = p[:, None, :] - self.posts[None, :, :2]; dist = np.sqrt((d ** 2).sum(2)) + 1e-9; pen = self.posts[None, :, 2] + rad - dist
        j = pen.argmax(1); k = np.arange(len(p)); pm = pen[k, j]; hit = pm > 0
        depth[hit] = pm[hit]; nrm[hit] = d[k, j][hit] / dist[k, j][hit, None]; return depth, nrm


def _branch(rng, c, a, L, r0, r1, bend, step=0.5):
    """a bent centre line (its sideways drift drifts), posts every `step` with radius tapering r0 -> r1"""
    n = max(2, int(L / step)); e = np.array([np.cos(a), np.sin(a)]); nv = np.array([-e[1], e[0]]); off, dr, pts = 0.0, rng.uniform(-1, 1), []
    for i in range(n + 1):
        t = (i / n - 0.5) * L
        if i: dr = 0.6 * dr + rng.uniform(-1, 1) * 0.8; off += dr * bend * step
        pts.append((c + e * t + nv * off, r0 + (r1 - r0) * i / n))
    return pts


def _side(rng, pts, L, thick):
    k = int(rng.integers(1, max(2, len(pts) - 2))); (q, r), (q2, _) = pts[k], pts[min(len(pts) - 1, k + 1)]
    h = math.atan2(*(q2 - q)[::-1]) + rng.choice([-1, 1]) * rng.uniform(0.6, 1.2); r0 = max(0.24, r * thick); n = max(2, int(L / 0.5)); out = []; curl = 0.0; q = q.copy()
    for i in range(1, n + 1):
        curl = 0.7 * curl + (rng.random() - 0.5) * 0.22; h += curl; q = q + 0.5 * np.array([np.cos(h), np.sin(h)]); out.append((q.copy(), r0 + (0.16 - r0) * i / n))
    return out


def wood_world(rng, trees=2, branches=5, keep=3.0, R=18.0):
    """as the toy's scatterWood, scaled to the 20 m disc: fallen trees (8-12 m, 4-6 side branches), branches (4-8 m, 1-2 stubs).
    Nothing within `keep` m of the centre (the bug's start)."""
    posts = []
    def put(L, r0, r1, bend, nside, slo, shi):
        for _ in range(40):
            c = rng.uniform(keep + 2, R) * np.array([np.cos(a := rng.uniform(0, 2 * np.pi)), np.sin(a)])
            pts = _branch(rng, c, rng.uniform(0, 2 * np.pi), L, r0, r1, bend)
            for _ in range(nside): pts += _side(rng, pts, rng.uniform(slo, shi), 0.62)
            P = np.array([[q[0], q[1], max(0.2, r)] for q, r in pts])
            if np.all(np.hypot(P[:, 0], P[:, 1]) > keep + P[:, 2]): posts.extend(P.tolist()); return
    for _ in range(trees): put(rng.uniform(8, 12), rng.uniform(0.6, 0.8), rng.uniform(0.35, 0.45), 0.28, int(rng.integers(4, 7)), 2.5, 5)
    for _ in range(branches): put(rng.uniform(4, 8), rng.uniform(0.38, 0.5), 0.24, 0.4, int(rng.integers(1, 3)), 1.5, 3)
    return WoodWorld(posts)


def feel(head, th, posts, phis, L=None):
    """feelers from the head at angles phis (rad from the heading, left > 0), length L. -> touch per feeler in [0, 1]:
    1 - (distance along the feeler to the first contact) / L (world.sense's formula with reach = L)"""
    L = FLEN if L is None else L; out = np.zeros(len(phis))
    if not len(posts): return out
    near = posts[np.hypot(posts[:, 0] - head[0], posts[:, 1] - head[1]) < L + 1.2]
    if not len(near): return out
    d = near[:, :2] - head
    for k, ph in enumerate(phis):
        a = th + ph; tip = np.array([np.cos(a), np.sin(a)]); along = d @ tip; off = np.abs(d @ np.array([-tip[1], tip[0]]))
        ok = (along > 0) & (off < near[:, 2] + 0.2)
        if ok.any(): out[k] = float(np.clip(1 - (along[ok] - near[ok, 2]) / L, 0, 1).max())
    return out


def angles(c):
    """feeler angles from the clock value c in [-1, 1] (the bug's own walking clock ring)"""
    if PHASE == 'mirror': return np.array([BASE_ANG + SCAN * c, -(BASE_ANG + SCAN * c)])
    return np.array([BASE_ANG + SCAN * c, -BASE_ANG + SCAN * c])          # in phase: both sweep left, then right


def arrows(t, phis):
    """touch arrows in the head frame (lateral, forward), left > 0: the field-port reading of 'touch at this angle'"""
    return np.stack([t * np.sin(phis), t * np.cos(phis)], 1)


# ------------------------------------------------------------------ teachers (hand rules; the bar the school must reach)
class Teacher:
    """latch=False: the old antenna teacher on (left, right) touch (v3's teacher).
    latch=True: the antenna BOARD's rule, exactly what the stacked shelf parts were taught: the two feeler arrows are averaged and pass a
    mirror join, u = (-mean lateral, mean forward) = (side, strength); COMMIT: hm = max(u_y, .99 hm), d = sign(u_x) at onset, kept while
    hm >= .04, c = d min(1, .3 + 1.4 hm); OVERRIDE: steer = clip(s + 2 c)."""
    def __init__(self, latch=True, decay=float(os.environ.get('DECAY', '0.99')), on=0.04):
        self.latch, self.decay, self.on = latch, decay, on; self.hm = 0.0; self.d = 0.0

    def step(self, s, ar, t):
        if not self.latch:
            fl, fr = t; m = max(fl, fr); mn = min(fl, fr); return float(np.clip((1 - m) * s + 2.0 * (fr - fl) + 1.5 * mn, -1, 1))
        u = board_in(ar); self.hm = max(float(u[1]), self.hm * self.decay)
        if self.hm < self.on: self.d = 0.0
        elif self.d == 0.0 or not LATCH: self.d = 1.0 if u[0] >= 0 else -1.0
        c = (self.d * min(1.0, 0.3 + 1.4 * self.hm) if LEVEL else self.d) if self.d else 0.0
        return float(np.clip(s + 2 * c, -1, 1))


def board_in(ar):
    """the two feeler arrows [2, 2] -> the commit part's field: their mean through a mirror join (lateral flipped: turn AWAY)"""
    u = ar.mean(0); return np.array([-u[0], u[1]])


class Board:
    """the antenna as stacked shelf parts, no retraining: feeler arrows -> mean + mirror join -> [HOLD (strength -> held strength)] ->
    COMMIT (mirror pair) -> join -> OVERRIDE (mirror pair) with the seek steer. Each join is the standard port (one tick late)."""
    def __init__(self, commit, override, hold=None):
        mk = lambda n, job: HandPart(job, hold is not None) if n == 'hand' else PairCell(n)
        self.c = mk(commit, 'commit') if isinstance(commit, str) else commit
        self.o = mk(override, 'override'); self.hd = mk(hold, 'hold') if hold else None; self.cp = 0.0; self.hp = 0.0

    def step(self, s, ar, t):
        u = board_in(ar)
        if self.hd is not None:
            hnew = self.hd.step(torch.tensor([[[u[1], 0.0]]], dtype=torch.float32)); u = np.array([u[0], self.hp]); self.hp = max(0.0, hnew)
        c = self.c.step(torch.tensor([[u]], dtype=torch.float32))
        out = self.o.step(torch.tensor([[[s, 0.0], [self.cp, 0.0]]], dtype=torch.float32)); self.cp = c; return out


class HandPart:
    """a part's teacher in its place on the board (for finding which trained part fails)"""
    def __init__(self, job, held):
        self.job, self.held, self.hm, self.d = job, held, 0.0, 0.0; self.decay = float(os.environ.get('DECAY', '0.99'))

    def step(self, f):
        f = f.reshape(-1, 2) if f.dim() > 1 else f
        if self.job == 'override': return float(np.clip(float(f[0, 0]) + 2 * float(f[1, 0]), -1, 1))
        if self.job == 'hold': self.hm = max(float(f[0, 0]), self.hm * self.decay); return self.hm
        side, m = float(f[0, 0]), float(f[0, 1]); self.hm = m if self.held else max(m, self.hm * self.decay)
        if self.hm < 0.04: self.d = 0.0
        elif self.d == 0.0: self.d = 1.0 if side >= 0 else -1.0
        return self.d * min(1.0, 0.3 + 1.4 * self.hm) if self.d else 0.0


class PairCell:
    """a shelf cell run as a mirror pair: (g(f) - g(mirror f)) / 2, mirror = every field arrow's x negated"""
    def __init__(self, name):
        m = lib.meta(name); p = lib.load(name); self.lay, self.outs = m['port']['slots'], m['port']['out_slices']; slots = [None if x == 'F' else p for x in self.lay]
        if DENS != 1:                                                  # the part at another point density (links averaged, points jittered)
            import density as DN
            DN.KEEP_HEAR = False; self.st = DN.DenseStrip(slots, DENS, True, np.random.default_rng(int(1000 * DENS) + len(name)))
        else: self.st = PT.Strip(slots)
        self.h = self.st.zeros(2)

    def step(self, f):
        if f.dim() == 2: f = f[:, None]
        ff = torch.cat([f, f * torch.tensor([-1.0, 1.0])], 0); self.h, a = self.st.step(self.h, ff); o = a[:, self.outs[0], 0]; return float(0.5 * (o[0] - o[1]))


def teacher_seq(s, A):
    """batch teacher on recorded inputs: s [B, T], A [B, T, 2 feelers, 2] -> [B, T]"""
    B, T = s.shape; y = np.zeros((B, T), np.float32)
    for b in range(B):
        tc = Teacher(True)
        for t in range(T):
            ar = A[b, t]; y[b, t] = tc.step(float(s[b, t]), ar, np.hypot(ar[:, 0], ar[:, 1]))
    return y


# ------------------------------------------------------------------ the trained mirror-pair cell
def mirror_fields(f):
    """f [..., 3, 2] = (steer, own=left arrow, other=right arrow) -> the mirrored world seen by the same cell:
    steer negated, lateral flipped, the two feelers swapped"""
    M = torch.tensor([-1.0, 1.0]); s = torch.stack([-f[..., 0, 0], torch.zeros_like(f[..., 0, 0])], -1)
    return torch.stack([s, f[..., 2, :] * M, f[..., 1, :] * M], -2)


def pair_run(st, f, noise=0.0):
    """st: a strip (port.Strip or DenseStrip) of the cell; f [B, T, 3, 2]. Both halves run in one batch. -> steer [B, T]"""
    B, T = f.shape[:2]; ff = torch.cat([f, mirror_fields(f)], 0); h = st.zeros(2 * B); out = []
    for t in range(T):
        h, ar = st.step(h, ff[:, t], noise); out.append(ar[:, OUTS[0], 0])
    o = torch.stack(out, 1); return 0.5 * (o[:B] - o[B:])


class CellAnt:
    """the trained cell as a live module (both mirror halves)"""
    def __init__(self, name):
        p = lib.load(name); self.st = PT.Strip([None if s == 'F' else p for s in LAY]); self.h = self.st.zeros(2)

    def step(self, s, ar, t):
        f = torch.tensor(np.concatenate([[[s, 0.0]], ar], 0)[None], dtype=torch.float32); ff = torch.cat([f, mirror_fields(f)], 0)
        self.h, a = self.st.step(self.h, ff); o = a[:, OUTS[0], 0]; return float(0.5 * (o[0] - o[1]))


class OldCell:
    """the shelf's antenna v3 cell on fixed feelers (fl, fr), as in the toy"""
    def __init__(self, name): self.c = CP.Cell(name)
    def step(self, s, ar, t): return float(self.c.step(torch.tensor([[[s, 0.0], [t[0], t[1]]]], dtype=torch.float32))[0, 0])


class AntHook:
    """sits where compose.Brain calls its antenna cell: takes the seek steer, gives the steer on to the cord"""
    def __init__(self, mod): self.mod = mod; self.ar = np.zeros((2, 2)); self.t = np.zeros(2); self.rec = []
    def step(self, x):
        s = float(x[0, 0, 0]); out = self.mod.step(s, self.ar, self.t)
        if REC: self.rec.append((s, self.ar.copy(), out))
        return torch.tensor([[out]])


REC = int(os.environ.get('REC', '0'))
DENS = float(os.environ.get('DENS', '1'))            # trained parts on the board run at this point density
LATCH = int(os.environ.get('LATCH', '1'))            # LATCH=0: the side is read afresh every tick (only the strength is held)
LEVEL = int(os.environ.get('LEVEL', '1'))            # LEVEL=0: the commit says only the side (c = d), no strength


def _libarena():
    import importlib.util
    sp = importlib.util.spec_from_file_location('libarena', os.path.join(HERE, 'arena.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def module(arm):
    if arm == 'none': return None, False
    if arm.startswith('v3'): return OldCell(f'antenna_v3_s{arm[-1]}'), False
    if arm == 'hand_fixed_old': return Teacher(False), False
    if arm == 'hand_fixed': return Teacher(True), False
    if arm == 'hand_scan': return Teacher(True), True
    if arm.startswith('board'):                                   # board:<commit part>:<override part>[:fixed]
        a = arm.split(':'); hold = next((x[5:] for x in a[3:] if x.startswith('hold=')), None)
        return Board(a[1], a[2], hold), 'fixed' not in a[3:]
    if arm.startswith('cell'): return CellAnt(arm.split(':')[1]), True
    raise ValueError(arm)


@torch.no_grad()
def day_wood(brain, ns, world_seed, arm, track=False):
    import milli as M, crawl as C, seek as SK
    rng = np.random.default_rng(world_seed); e = M.Millipede(ns); e.reset(world_seed); e.th = rng.uniform(0, 2 * np.pi); wd = wood_world(rng); e.world = wd
    mod, scan = module(arm) if isinstance(arm, str) else arm()
    hook = None
    if mod is not None: hook = AntHook(mod); brain.ant = hook
    def place(n):
        f = BG.new_food(rng, n)
        for i in range(n):
            while not wd.ground(f[i:i + 1])[0] or min(np.hypot(*(wd.posts[:, :2] - f[i]).T)) < 0.8: f[i] = BG.new_food(rng, 1)[0]
        return f
    food = place(BG.NFOOD); eaten = 0; steps = int(BG.SECS / C.DT); heads = []; touch = 0; path = []; feelt = 0; food0 = food.round(3).tolist(); fev = []
    for t in range(steps):
        c, _ = e.shape(); head = e.to_world(c[0] + np.array([M.SEG / 2, 0])); eye = SK.eyes(head, e.th, food)
        ck = float(brain.c_prev[0, 0]) if scan else 0.0; phis = angles(ck) if scan else np.array([BASE_ANG, -BASE_ANG])
        tt = feel(head, e.th, wd.posts, phis); feelt += float(tt.max() > 0)
        if hook is not None: hook.t = tt; hook.ar = arrows(tt, phis)
        act, s0 = brain.step(eye, e.a, e.h, e.side, e.sg, feel=(0.0, 0.0))
        *_, info = e.step(act); heads.append(head.copy()); touch += float(e.touch.any())
        if track and t % 2 == 0:
            cw = e.to_world(c); cm = getattr(hook.mod, 'c', None) if hook is not None else None
            path.append([round(float(head[0]), 3), round(float(head[1]), 3), round(float(e.th), 3), [round(float(v), 3) for v in phis], [round(float(v), 3) for v in tt], round(float(s0), 3),
                         cw.round(3).tolist(), round(float(getattr(cm, 'd', 0.0) or 0.0), 1), round(float(getattr(hook.mod, 'hp', 0.0)), 3) if hook is not None else 0.0])
        d = np.hypot(*(food - head).T); hit = d < BG.EAT
        if hit.any():
            eaten += int(hit.sum()); food[hit] = place(int(hit.sum()))
            if track: fev.append([len(path) - 1, food.round(3).tolist()])
    H = np.array(heads); w = int(5 / C.DT); moves = [np.hypot(*(H[i + w] - H[i])) for i in range(0, len(H) - w, w)]
    out = dict(eaten=eaten, stuck=float(np.mean(np.array(moves) < 0.3)), touching=touch / steps, feeling=feelt / steps)
    if track: out.update(path=path, posts=wd.posts.round(3).tolist(), food0=food0, food_events=fev)
    if REC and hook is not None: out['rec'] = hook.rec
    return out


def arena():
    AR = _libarena()
    arm = os.environ.get('ARM', 'none'); NS, MIXES, WORLDS = int(os.environ.get('NS', '4')), int(os.environ.get('MIXES', '8')), int(os.environ.get('WORLDS', '6'))
    W0 = int(os.environ.get('W0', '300000')); res = []; t0 = time.time()
    for mx in range(MIXES):
        rng = np.random.default_rng(1000 * NS + mx); spec = CP.random_spec(NS, rng, AR.pools('C', rng), AR.PIECE, AR.CLOCK_N); e = []
        for w in range(WORLDS):
            r = day_wood(CP.Brain(spec), NS, W0 + w, arm); e.append(r['eaten']); res.append(dict(mix=mx, world=w, **r))
        print(f'{arm} mix {mx}: food {np.mean(e):.2f} stuck {np.mean([x["stuck"] for x in res if x["mix"] == mx]):.3f} {time.time() - t0:.0f}s', flush=True)
    tag = os.environ.get('TAG', '')
    summ = dict(arm=arm, scan=SCAN, phase=PHASE, flen=FLEN, ns=NS, mixes=MIXES, worlds=WORLDS, w0=W0,
                food_mean=float(np.mean([r['eaten'] for r in res])), food_mix_medians=[float(np.mean([r['eaten'] for r in res if r['mix'] == m])) for m in range(MIXES)],
                stuck=float(np.mean([r['stuck'] for r in res])), touching=float(np.mean([r['touching'] for r in res])), rows=res)
    fn = f'{OUT}/arena_{arm.replace(":", "_")}{tag}.json'; json.dump(summ, open(fn, 'w'), indent=1)
    print(f'{arm}{tag}: food {summ["food_mean"]:.2f} stuck {summ["stuck"]:.3f} touching {summ["touching"]:.3f} -> {fn}', flush=True)


# ------------------------------------------------------------------ recording and school
def record():
    """input sequences (seek steer, feeler arrows) from days with the hand scan teacher driving; cut into 150-tick windows that hold a touch
    (plus some without). A second pass (DAGGER=<cell name>) records with the cell driving."""
    global REC
    REC = 1; AR = _libarena()
    drv = os.environ.get('DAGGER', ''); arm = f'cell:{drv}' if drv else 'hand_scan'; seed = int(os.environ.get('SEED', '1'))
    S, A = [], []; rng0 = np.random.default_rng(seed)
    for mx in range(int(os.environ.get('MIXES', '6'))):
        rng = np.random.default_rng(5000 + 100 * seed + mx); spec = CP.random_spec(4, rng, AR.pools('C', rng), AR.PIECE, AR.CLOCK_N)
        for w in range(int(os.environ.get('WORLDS', '4'))):
            r = day_wood(CP.Brain(spec), 4, 700000 + 1000 * seed + 10 * mx + w, arm)
            s = np.array([x[0] for x in r['rec']], np.float32); a = np.array([x[1] for x in r['rec']], np.float32); tch = np.hypot(a[..., 0], a[..., 1]).max(1)
            for i in range(0, len(s) - 150, 50):
                if tch[i:i + 150].max() > 0 or rng0.random() < 0.15: S.append(s[i:i + 150]); A.append(a[i:i + 150])
            print(f'record mix {mx} world {w}: food {r["eaten"]} stuck {r["stuck"]:.2f} windows {len(S)}', flush=True)
    fn = f'{OUT}/rec_s{seed}{"_dag" if drv else ""}.pt'; torch.save(dict(s=torch.tensor(np.array(S)), A=torch.tensor(np.array(A))), fn); print('wrote', fn, len(S))


def school():
    import school as SC, density as DN
    DN.KEEP_HEAR = False
    seed = int(os.environ.get('SEED', '1')); steps = int(os.environ.get('STEPS', '2000')); torch.manual_seed(seed); rng = np.random.default_rng(seed + 77)
    recs = [torch.load(f'{OUT}/{f}') for f in sorted(os.listdir(OUT)) if f.startswith('rec_s') and f.endswith('.pt')]
    S = torch.cat([r['s'] for r in recs]); A = torch.cat([r['A'] for r in recs]); n = len(S); te = np.random.default_rng(0).permutation(n)[:max(32, n // 8)]
    tr = np.setdiff1d(np.arange(n), te); Y = torch.tensor(teacher_seq(S.numpy(), A.numpy()))
    print(f'school s{seed}: {len(tr)} train windows, {len(te)} test, {steps} steps', flush=True)
    net = SC.Part(seed); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time(); MS = [0.5, 0.75, 1.0, 2.0, 3.0]
    def fields(i, flip=None):
        s, a = S[i], A[i]
        if flip is not None:                                              # mirrored copies: the world seen in a mirror (half the batch)
            s = torch.where(flip[:, None], -s, s); M = torch.tensor([-1.0, 1.0]); am = torch.stack([a[:, :, 1] * M, a[:, :, 0] * M], 2); a = torch.where(flip[:, None, None, None], am, a)
        return torch.cat([torch.stack([s, torch.zeros_like(s)], -1)[:, :, None], a], 2)
    for step in range(1, steps + 1):
        i = torch.tensor(rng.choice(tr, 32)); flip = torch.tensor(rng.random(32) < 0.5); f = fields(i, flip)
        y = Y[i]; y = torch.where(flip[:, None], -y, y)
        st = DN.DenseStrip([None if s == 'F' else net.part() for s in LAY], float(rng.choice(MS)), True, rng)
        out = pair_run(st, f, PT.NOISE); loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'antscan s{seed} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p, S[te], A[te], Y[te])
    name = f'antscan_avg_s{seed}'
    meta = dict(kind='cell', job='antscan', seed=seed, port=dict(slots=LAY, out_slices=OUTS, fields=['(steer in, 0)', 'own (left) feeler arrow t(sin phi, cos phi)', 'other (right) feeler arrow'],
                outputs=['steer out'], pair='mirror pair: steer = (g(x) - g(mirror x)) / 2'),
                school=dict(script='library/antscan.py school', env=dict(SEED=seed, STEPS=steps), windows=len(tr), avg=True, ms=MS,
                            teacher='latch: at the first touch commit to turning away from the side of the summed touch arrows; hold while the held touch (decay .96/tick) > .04; steer (1-hm) s + d min(1, .3 + 1.4 hm)'),
                scores=sc, ready=sc['m1']['rmse'] <= 0.10, bar='RMSE to the teacher <= 0.10 on held-out arena windows at 1x', hist=hist)
    lib.save(name, p, meta); json.dump(meta, open(f'{OUT}/school_s{seed}.json', 'w'), indent=1); print(name, json.dumps(sc), flush=True)


@torch.no_grad()
def test(p, S, A, Y):
    import density as DN
    DN.KEEP_HEAR = False; f = torch.cat([torch.stack([S, torch.zeros_like(S)], -1)[:, :, None], A], 2); out = {}
    tch = (torch.sqrt((A ** 2).sum(-1)).amax(-1) > 0) | (Y.abs() > 0.5)
    for m in (0.5, 1.0, 2.0, 3.0):
        rs, ss = [], []
        for dr in range(2 if m != 1 else 1):
            st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, np.random.default_rng(100 * dr + int(10 * m))) if m != 1 else PT.Strip([None if s == 'F' else p for s in LAY])
            o = pair_run(st, f); e = (o[:, 3:] - Y[:, 3:]); rs.append(float(torch.sqrt((e ** 2).mean())))
            k = tch[:, 3:] & (Y[:, 3:].abs() > 0.2); ss.append(float(((o[:, 3:] > 0) == (Y[:, 3:] > 0))[k].float().mean()))
        out[f'm{m:g}'] = dict(rmse=round(float(np.mean(rs)), 4), sign_when_turning=round(float(np.mean(ss)), 4))
    return out


def density_cmd(name):
    recs = [torch.load(f'{OUT}/{f}') for f in sorted(os.listdir(OUT)) if f.startswith('rec_s') and f.endswith('.pt')]
    S = torch.cat([r['s'] for r in recs]); A = torch.cat([r['A'] for r in recs]); te = np.random.default_rng(0).permutation(len(S))[:max(32, len(S) // 8)]
    Y = torch.tensor(teacher_seq(S[te].numpy(), A[te].numpy())); print(name, json.dumps(test(lib.load(name), S[te], A[te], Y)))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'arena'
    dict(arena=arena, record=record, school=school, density=lambda: density_cmd(sys.argv[2]))[cmd]()
