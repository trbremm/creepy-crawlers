"""Spider arena (owner, 2026-12-02 20:02: "an arena of spiders that need to eat each other; the top 3 get their genes mixed;
rich obstacles and food"; 20:03: "collect all training there, all of them should have live training").
  SEED=1 python arena.py            (env below)   -> runs/arena/<name>_*.npz, results/arena/<name>.jsonl
Everything trained so far goes into one creature:
  body    crawl.Crawler with 8 legs (rigid body, whole-body support polygon, so every leg holds the whole body up), run in a
          batch for all spiders at once (BatchCrawler; checked against crawl.Crawler step by step, see check()).
  legs    main's trained `legg` leg rule (runs/target_legg_6_3.npz, 28 numbers, steered by a turn command), batched.
  skills  the dot-trained skill brains from skills.py / forage.py, unchanged at the start, each seeing only the senses it was
          trained on:  food   = seek_3  with the target = nearest food item
                       hunt   = seek_3  with the target = nearest weaker spider (energy < 0.8 x own)
                       flee   = flee_2  with the danger = nearest stronger spider (energy > 1.25 x own) within 25 m
                       avoid  = avoid_3 (antennae, touch)         hug    = hug_2 (antennae, touch)
                       listen = listen_1_v2 (ears: footfall "chirps" of every other spider)
                       smell  = warm_3 (food scent strength and whether it is rising)
                       forage = forage_1_drv (recurrent; food eyes, danger eyes, 3 antennae, hunger, fear)
  gate    the new part: 12 drives/summary senses -> 8 tanh -> 8 skill logits + 1 bite logit. Turn command = sum of the skills'
          turn commands weighted by softmax(logits). Bite when the bite logit > 0.
  bodies  (owner 20:13: "their bodies could also vary") 7 body genes, log scales clipped to +-0.5: size, body length,
          width, leg length of each of the 4 leg pairs. Size x: energy store, bite strength, belly weight and upkeep all x size^2,
          collision radius x size. Upkeep = 1.5/s x (0.5 size^2 + 0.5 mean leg length in m). Hips spread along the body length.
          The leg rule is the same for every body (it has no sense of its own leg length).
  life    "live training": the gate's output layer keeps learning during each spider's life by reward-modulated node
          perturbation: Gaussian noise (std sigma, a gene) on the 9 outputs, eligibility trace e <- lam e + noise x hidden
          (time constant 2 s), W += eta (r - baseline) e with r = the energy change since the last brain step. eta is a gene.
          Darwinian: children inherit the genes, not what their parents learned. PLAST=0 fixes eta = 0 (control).
World (70 x 70 m, walled by a ring of boulders): 25 boulders, 2 walls with an opening, 8 pits (fall in = die), 40 food items
(+25 energy, a new one appears elsewhere), corpses become food (+20). Energy starts at 60 (max 120) and drains 1.5 per second;
biting costs 3 per second, does 40 per second to the spider in front of the head (within 1.6 m) and gives the biter 75% of it.
Generation: POP (30) spiders share one arena for SECS (90 s). Fitness = seconds alive + 0.5 x energy gained (food + prey).
Next generation: the top 3 kept unchanged + POP - 3 children, each from two different parents among the top 3, with
crossover by block (each skill, the legs, each gate row, the plasticity genes come whole from one parent) and Gaussian
mutation (gate 0.1, skills 0.02, legs 0.01, plasticity 0.1 in log units).
Env: SEED, GENS (2000), POP (30), SECS (90), BODY (legs | dot), PLAST (1), KB (2: brain every KB physics steps), TAG, INIT
(path to a population .npz to start from, e.g. the end of a dot stage)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import crawl
from brain import CMD, YAW, SPD, TAU
E = os.environ.get
DT, AMAX, VA, VH, LEG, BELLY = crawl.DT, crawl.AMAX, crawl.VA, crawl.VH, crawl.LEG, crawl.BELLY
NLEG = 8
HALF = 35.0
E0, EMAX, DRAIN, BITE_COST, BITE_DMG, BITE_GAIN, FOOD_E, CORPSE_E = 60.0, 120.0, 1.5, 3.0, 40.0, 0.75, 25.0, 20.0
RB, EAT, BITE_R = 0.6, 1.5, 1.6
EYES, ANT5, ANTL, EARS, EARD = np.deg2rad([45.0, -45.0]), np.deg2rad([70.0, 25.0, 0.0, -25.0, -70.0]), 6.0, np.deg2rad([90.0, -90.0]), 30.0
ANT3, SEE = np.deg2rad([25.0, 0.0, -25.0]), 15.0
PATCH = np.deg2rad([60.0, 0.0, -60.0])
SWEEP_BITE = float(E('SWEEP_BITE', '0.25'))
SWEEP_DRAIN = float(E('SWEEP_DRAIN', '0.5'))
FITW = E('FITW', 'survive')      # sweep world only: 'survive' = seconds alive + 0.1 x energy gained + 60 if alive at the end; 'default' = as elsewhere
SKILLS = [('food', 'skill_seek_3'), ('hunt', 'skill_seek_3'), ('flee', 'skill_flee_2'), ('avoid', 'skill_avoid_3'),
          ('hug', 'skill_hug_2'), ('listen', 'skill_listen_1_v2'), ('smell', 'skill_warm_3'), ('forage', 'forage_1_drv')]
NK = len(SKILLS); NI = 22; H6 = 6; NSK = H6 * NI + H6 + 2 * H6 + 2      # 152 numbers per skill brain
HF = 8; NFG = HF * (9 + HF + 1) + HF + 1                                # forage brain, 153
NG_IN, NG_H, NG_OUT = 12, 8, NK + 1
LEGS_N = 28


# ---------------------------------------------------------------- genome layout
def layout():
    blocks, i = {}, 0
    def add(name, n):
        nonlocal i; blocks[name] = (i, i + n); i += n
    for r in range(NG_H): add(f'g1_{r}', NG_IN + 1)          # gate hidden rows (weights + bias)
    for r in range(NG_OUT): add(f'g2_{r}', NG_H + 1)          # gate output rows (plastic)
    for k, (nm, _) in enumerate(SKILLS): add(f'sk_{nm}', NFG if nm == 'forage' else NSK)
    add('legs', LEGS_N); add('body', 7); add('plast', 2)      # body: log size, log body length, log width, log leg length x 4 pairs; plast: log eta, log sigma
    return blocks, i
BLOCKS, NGENE = layout()
MUT = {'g1': 0.1, 'g2': 0.1, 'sk': 0.02, 'legs': 0.01, 'body': 0.05, 'plast': 0.1}
BODY_CLIP = 0.5          # each body gene is a log scale clipped to +-0.5 (x 0.61 .. x 1.65)
PAIR = np.arange(NLEG) // 2


def seed_genome(rng):
    g = np.zeros(NGENE)
    for name, (a, b) in BLOCKS.items():
        if name.startswith('g1'): g[a:b] = rng.standard_normal(b - a) * 0.5
        elif name.startswith('g2'): g[a:b] = rng.standard_normal(b - a) * 0.5
    for nm, f in SKILLS:
        a, b = BLOCKS[f'sk_{nm}']; g[a:b] = np.load(f'{HERE}/runs/{f}.npz')['theta']
    a, b = BLOCKS['legs']; g[a:b] = np.load(f'{HERE}/runs/target_legg_6_3.npz')['theta']
    a, b = BLOCKS['plast']; g[a:b] = [np.log(0.05), np.log(0.3)]
    return g


def blk(G, name): a, b = BLOCKS[name]; return G[:, a:b]


def body_traits(G):
    """Body genes -> size (S,), body length, width, leg lengths (S, 8), hips (S, 8, 2). Size scales energy store, bite and
    upkeep with size^2; leg length costs upkeep too (drain = DRAIN x (0.5 size^2 + 0.5 x mean leg length / 1 m))."""
    b = np.clip(blk(G, 'body'), -BODY_CLIP, BODY_CLIP); S = len(G); side = np.where(np.arange(NLEG) % 2 == 0, 1.0, -1.0)
    size, blen, wid = np.exp(b[:, 0]), 2.4 * np.exp(b[:, 1]), 0.6 * np.exp(b[:, 2]); legl = LEG * np.exp(b[:, 3:7])[:, PAIR]
    hx = blen[:, None] * np.linspace(0.5, -0.5, NLEG // 2)[None, PAIR]; hip = np.stack([hx, side[None] * wid[:, None] / 2 * np.ones((S, 1))], 2)
    return dict(size=size, blen=blen, wid=wid, legl=legl, hip=hip)


# ---------------------------------------------------------------- batched body and legs
class BatchCrawler:
    """crawl.Crawler (no slope, no claws, no self collision) for S bodies at once."""
    def __init__(self, S, n=NLEG, hip=None, L=None):
        ref = crawl.Crawler(n); self.S, self.n = S, n; self.side = ref.side
        self.hip = np.broadcast_to(ref.hip, (S, n, 2)) if hip is None else hip; self.L = np.full((S, n), LEG) if L is None else L; self.belly_w = np.full(S, BELLY)
        self.pos = np.zeros((S, 2)); self.th = np.zeros(S); self.a = np.zeros((S, n)); self.h = np.zeros((S, n))

    def feet(self): return self.hip + self.L[..., None] * np.stack([np.sin(self.a), self.side * np.cos(self.a)], 2)

    def grip(self): return np.clip((0.5 - self.h) / 0.2, 0, 1)

    def obs(self, v, belly): return np.stack([self.a / AMAX, self.h * 2 - 1, self.grip()], 2), np.concatenate([v, belly[:, None].astype(float)], 1)

    def step(self, act, alive):
        act = np.clip(act, -1, 1) * alive[:, None, None]; S = self.S
        a2 = np.clip(self.a + VA * act[..., 0] * DT, -AMAX, AMAX); h2 = np.clip(self.h + VH * act[..., 1] * DT, 0, 1)
        adot = (a2 - self.a) / DT; p = self.feet(); w = self.grip() * alive[:, None]
        u = self.L[..., None] * adot[..., None] * np.stack([np.cos(self.a), -self.side * np.sin(self.a)], 2)
        g = w > 0.5; k = g.sum(1); ang = np.where(g, np.arctan2(p[..., 1], p[..., 0]), np.inf); srt = np.sort(ang, 1)
        with np.errstate(invalid="ignore"): d = np.diff(srt, axis=1)
        d = np.where(np.isfinite(d), d, -1.0); mg = d.max(1)
        last = np.take_along_axis(srt, np.maximum(k - 1, 0)[:, None], 1)[:, 0]; wrap = srt[:, 0] + 2 * np.pi - last
        belly = ~((k >= 3) & (np.maximum(mg, np.where(k >= 1, wrap, 9.0)) < np.pi))
        Jp = np.stack([-p[..., 1], p[..., 0]], 2); A = np.zeros((S, 3, 3)); b = np.zeros((S, 3))
        A[:, 0, 0] = A[:, 1, 1] = w.sum(1); A[:, 0, 2] = A[:, 2, 0] = (w * Jp[..., 0]).sum(1); A[:, 1, 2] = A[:, 2, 1] = (w * Jp[..., 1]).sum(1)
        A[:, 2, 2] = (w * (Jp ** 2).sum(2)).sum(1); b[:, :2] = -(w[..., None] * u).sum(1); b[:, 2] = -(w * (Jp * u).sum(2)).sum(1)
        A += np.eye(3)[None] * (1e-6 + self.belly_w[:, None, None] * belly[:, None, None])
        v = np.linalg.solve(A, b[..., None])[..., 0]; c, s = np.cos(self.th), np.sin(self.th)
        self.pos = self.pos + DT * np.stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1]], 1); self.th = self.th + DT * v[:, 2]
        self.a, self.h = a2, h2
        return self.obs(v, belly)


class BatchLegGain:
    """crawl_target.LegGain for S bodies, each with its own 28 numbers."""
    def __init__(self, theta, side, rng):
        S, n = len(theta), len(side); i = np.arange(n); self.side = side
        self.w0 = 2 * np.pi * 1.5 * np.exp(theta[:, 0]); self.Fp = theta[:, 1:6]; self.cw = theta[:, 6:9]; self.cpsi = theta[:, 9:12]
        self.W = theta[:, 12:26].reshape(S, 2, 7); self.G = theta[:, 26:28]
        nb = np.stack([i ^ 1, i - 2, i + 2], 1); ok = (nb >= 0) & (nb < n); self.nb = np.where(ok, nb, 0); self.ok = ok.astype(float)
        self.phi = rng.uniform(0, 2 * np.pi, (S, n))

    def act(self, leg, body, cmd):
        S, n = leg.shape[:2]; c = cmd[:, None] * self.side[None]
        f = np.concatenate([leg, np.broadcast_to(body[:, None, 3:4], (S, n, 1)), c[..., None]], 2)
        coup = (self.ok[None] * self.cw[:, None, :] * np.sin(self.phi[:, self.nb] - self.phi[:, :, None] - self.cpsi[:, None, :])).sum(2)
        self.phi = self.phi + (self.w0[:, None] * (1 + np.tanh(np.einsum('snf,sf->sn', f, self.Fp))) + 2 * np.pi * coup) * DT
        osc = np.einsum('snk,sok->sno', np.stack([np.cos(self.phi), np.sin(self.phi)], 2), self.W[:, :, :2]) * (1 + c[..., None] * self.G[:, None, :])
        rest = np.einsum('snk,sok->sno', np.concatenate([leg, c[..., None], np.ones((S, n, 1))], 2), self.W[:, :, 2:])
        return np.tanh(osc + rest)


def check(steps=300):
    """Batched body + legs against crawl.Crawler + LegGain, same seeds and commands."""
    from crawl_target import LegGain
    th = np.load(f'{HERE}/runs/target_legg_6_3.npz')['theta']; S = 3; cmds = np.array([0.0, 0.5, -1.0])
    B = BatchCrawler(S); rng = np.random.default_rng(0); L = BatchLegGain(np.tile(th, (S, 1)), B.side, rng); phi0 = L.phi.copy()
    leg, body = B.obs(np.zeros((S, 3)), np.zeros(S, bool)); err = 0.0
    refs = []
    for s in range(S):
        env = crawl.Crawler(NLEG); lg, bd = env.reset(); ctrl = LegGain(); ctrl.reset(th, np.random.default_rng(1), env); ctrl.phi = phi0[s].copy(); refs.append([env, ctrl, lg, bd])
    for t in range(steps):
        leg, body = B.step(L.act(leg, body, cmds), np.ones(S, bool))
        for s, r in enumerate(refs):
            r[2], r[3], _ = r[0].step(r[1].act(r[2], r[3], cmds[s])); err = max(err, float(np.abs(r[0].pos - B.pos[s]).max()), abs(r[0].th - B.th[s]))
    return err, [(r[0].pos.round(2).tolist(), round(r[0].th, 2)) for r in refs]


# ---------------------------------------------------------------- world
def border():
    bo = []
    for t in np.arange(-HALF, HALF, 1.5):
        for x, y in ((t, -HALF - 0.6), (t, HALF + 0.6), (-HALF - 0.6, t), (HALF + 0.6, t)): bo.append((x, y, 1.0))
    return bo


def random_pits(rng, bo, n, rmin=1.0, rmax=2.5, region=None):
    pits = []; bo = np.array(bo)
    while len(pits) < n:
        p = rng.uniform(-HALF + 4, HALF - 4, 2); r = rng.uniform(rmin, rmax)
        if region is not None and not region(p): continue
        if (np.hypot(*(bo[:, :2] - p).T) > bo[:, 2] + r + 1).all(): pits.append((*p, r))
    return pits


def make_world(rng, scen='open'):
    """Scenarios (owner 2026-12-03 05:05: "mazes, two sided worlds with narrow bridges, etc."):
      open    25 boulders, 2 walls with an opening, 8 pits (the first arena)
      forest  80 smaller boulders (0.5-1.4 m), 4 pits: crowded, short sight lines
      maze    a 7 x 7 grid of 10 m rooms, walls of boulders, each removed wall a 4 m doorway; a perfect maze (depth-first)
              plus 15% extra doorways for loops; 4 small pits in rooms
      bridges a chasm of pits (radius 3) across the middle with 2 bridges 2 m wide at their narrowest; spiders start on both sides,
              75% of the food grows on one side (chosen per generation), so it pays to cross
      sweep   (v4) a chasm 6-10 m wide (pit radius 3-5 m per stretch) with 4 bridges 2-4.5 m wide, food anywhere, every spider starting on the left, and two deadly moving walls
              (sweep_fronts, owner 2026-12-03 08:30: "flee a moving wall ... to force crossing the bridge"). The nearest wall
              point is the danger seen by the flee skill and the danger eyes when it is closer than 25 m (and than any stronger spider)
    Returns boulders (n, 3), pits (n, 3) and a food sampler side(p) -> True where food may grow (None = anywhere)."""
    bo = border(); side = None
    if scen == 'open':
        for _ in range(25): bo.append((*rng.uniform(-HALF + 3, HALF - 3, 2), rng.uniform(0.8, 2.5)))
        for _ in range(2):
            c = rng.uniform(-HALF + 12, HALF - 12, 2); ln = rng.uniform(16, 26); vert = rng.uniform() < 0.5; gap = rng.uniform(-ln / 2 + 3, ln / 2 - 3)
            for t in np.arange(-ln / 2, ln / 2, 1.0):
                if abs(t - gap) > 2.5: bo.append((c[0] + (0 if vert else t), c[1] + (t if vert else 0), 0.6))
        pits = random_pits(rng, bo, 8)
    elif scen == 'forest':
        for _ in range(80): bo.append((*rng.uniform(-HALF + 2, HALF - 2, 2), rng.uniform(0.5, 1.4)))
        pits = random_pits(rng, bo, 4)
    elif scen == 'maze':
        n, cs = 7, 2 * HALF / 7; open_ = set(); seen = {(0, 0)}; stack = [(0, 0)]
        while stack:
            c = stack[-1]; nb = [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= c[0] + dx < n and 0 <= c[1] + dy < n and (c[0] + dx, c[1] + dy) not in seen]
            if not nb: stack.pop(); continue
            q = nb[rng.integers(len(nb))]; open_.add(frozenset((c, q))); seen.add(q); stack.append(q)
        for i in range(n):
            for j in range(n):
                for q in ((i + 1, j), (i, j + 1)):
                    if q[0] < n and q[1] < n and frozenset(((i, j), q)) not in open_ and rng.uniform() < 0.15: open_.add(frozenset(((i, j), q)))
        X = lambda i: -HALF + i * cs
        for i in range(n):
            for j in range(n):
                for q, vert in (((i + 1, j), True), ((i, j + 1), False)):
                    if q[0] >= n or q[1] >= n: continue
                    door = frozenset(((i, j), q)) in open_
                    for t in np.arange(0.5, cs, 1.0):
                        if door and abs(t - cs / 2) < 2.0: continue
                        bo.append((X(i + 1), X(j) + t, 0.6) if vert else (X(i) + t, X(j + 1), 0.6))
        pits = random_pits(rng, bo, 4, 0.8, 1.5)
    elif scen in ('bridges', 'sweep'):
        pits = []
        if scen == 'bridges':
            bridges = sorted([(rng.uniform(-HALF + 8, -5), 2.0), (rng.uniform(5, HALF - 8), 2.0)]); rads = [3.0, 3.0, 3.0]
        else:                                    # sweep v4 (owner 08:56: "more bridges, some a bit wider, the gap a bit longer in some parts")
            while True:
                ys = np.sort(rng.uniform(-HALF + 6, HALF - 6, 4))
                if np.diff(ys).min() > 10: break
            bridges = [(y, float(rng.uniform(2.0, 4.5))) for y in ys]; rads = list(rng.uniform(3.0, 5.0, len(bridges) + 1))
        lo = -HALF - 2
        for k in range(len(bridges) + 1):        # chasm segment k runs between bridge k-1 and bridge k, pit radius rads[k]; bridge width = gap at x = 0
            r = rads[k]; a_ = lo if k == 0 else bridges[k - 1][0] + bridges[k - 1][1] / 2 + r
            b_ = HALF + 2 if k == len(bridges) else bridges[k][0] - bridges[k][1] / 2 - r
            if b_ >= a_:
                for y in np.linspace(a_, b_, int(np.ceil((b_ - a_) / (0.8 * r))) + 1): pits.append((0.0, y, r))
        nb = len(bo)
        for _ in range(16): bo.append((*rng.uniform(-HALF + 3, HALF - 3, 2), rng.uniform(0.6, 1.8)))
        bo = bo[:nb] + [q for q in bo[nb:] if abs(q[0]) > q[2] + max(rads) + 1.5]                          # keep the chasm edges clear
        if scen == 'bridges': rich = rng.choice([-1, 1]); side = lambda p, rich=rich, rng=rng: (np.sign(p[0]) == rich) == (rng.uniform() < 0.75)
    else:
        raise ValueError(scen)
    return np.array(bo, float), np.array(pits, float).reshape(-1, 3), side


def free_points(rng, bo, pits, k, margin=1.5, avoid=None, avoid_d=0.0, where=None):
    out = []; ok = (lambda p: True) if where is None else where
    while len(out) < k:
        p = rng.uniform(-HALF + 2, HALF - 2, 2)
        if not ok(p): continue
        if (np.hypot(*(bo[:, :2] - p).T) > bo[:, 2] + margin).all() and (np.hypot(*(pits[:, :2] - p).T) > pits[:, 2] + margin).all():
            if avoid is None or len(avoid) == 0 or (np.hypot(*(avoid - p).T) > avoid_d).all(): out.append(p)
    return np.array(out)


def near_cache(pos, circ, reach):
    """Per body, the circles whose edge lies within reach (padded with a far-away dummy): (S, K, 3)."""
    d = np.hypot(*(circ[None, :, :2] - pos[:, None, :]).transpose(2, 0, 1)) - circ[None, :, 2]; m = d < reach
    K = max(1, int(m.sum(1).max())); idx = np.argsort(~m, axis=1, kind='stable')[:, :K]; out = circ[idx]
    out[~np.take_along_axis(m, idx, 1)] = (1e6, 1e6, 0.1); return out


def ray_ant_local(pos, th, angles, circ, rad):
    """ray_ant with a different circle set per body, circ (S, K, 3)."""
    ang = th[:, None] + angles[None]; u = np.stack([np.cos(ang), np.sin(ang)], 2)
    w = circ[:, None, :, :2] - pos[:, None, None, :]; rr = (circ[:, :, 2] + rad)[:, None, :]
    pr = (w * u[:, :, None, :]).sum(3); disc = rr ** 2 - (w ** 2).sum(3) + pr ** 2; sq = np.sqrt(np.maximum(disc, 0))
    t = np.where((disc >= 0) & (pr + sq > 0), np.maximum(pr - sq, 0), np.inf); return np.clip(1 - t.min(2) / ANTL, 0, 1)


def sweep_fronts(t):
    """The two moving walls of the sweep world (x of the left and right wall at time t). 
    Left wall: waits until 10 s, sweeps from the left edge to x = -3.5 (the chasm's edge) by 40 s, holds, goes back by 60 s.
    Right wall: waits until 50 s, sweeps from the right edge to x = +3.5 by 80 s, holds to the end (90 s).
    Spiders start on the left, so they must cross a bridge by 40 s and cross back between 50 and 80 s.
    v3 (owner 08:45): the walls PUSH bodies ahead of them (into the chasm, unless on or over a bridge) instead of killing."""
    lo, hi = -HALF - 1.0, HALF + 1.0
    fl = lo if t < 10 else (lo + (-3.5 - lo) * (t - 10) / 30 if t < 40 else (-3.5 if t < 50 else (-3.5 + (lo + 3.5) * (t - 50) / 10 if t < 60 else lo)))
    fr = hi if t < 50 else (hi + (3.5 - hi) * (t - 50) / 30 if t < 80 else 3.5)
    return fl, fr


def ray_ant(pos, th, angles, circ, rad):
    """Antennae: 1 - distance to the first circle along each ray / ANTL (as skills.antennae), for S bodies."""
    ang = th[:, None] + angles[None]; u = np.stack([np.cos(ang), np.sin(ang)], 2)               # (S, A, 2)
    w = circ[None, None, :, :2] - pos[:, None, None, :]; rr = (circ[:, 2] + rad)[None, None, :]
    pr = (w * u[:, :, None, :]).sum(3); disc = rr ** 2 - (w ** 2).sum(3) + pr ** 2; sq = np.sqrt(np.maximum(disc, 0))
    t = np.where((disc >= 0) & (pr + sq > 0), np.maximum(pr - sq, 0), np.inf); return np.clip(1 - t.min(2) / ANTL, 0, 1)


def look(pos, th, P, has):
    """skills.look for S bodies: two eyes' brightness and nearness of a point P (S, 2); zero where has is False."""
    d = P - pos; dist = np.hypot(d[:, 0], d[:, 1]); b = np.arctan2(d[:, 1], d[:, 0]) - th
    out = np.concatenate([(1 + np.cos(b[:, None] - EYES[None])) / 2, np.clip(1 - dist / 20.0, 0, 1)[:, None]], 1)
    return out * has[:, None]


def eye15(pos, th, P, valid):
    """forage.eye for S bodies over points P (S, M, 2) with a validity mask (S, M)."""
    d = P - pos[:, None, :]; dist = np.hypot(d[..., 0], d[..., 1]); ang = np.arctan2(d[..., 1], d[..., 0]) - th[:, None]
    br = np.clip(1 - dist / SEE, 0, 1)[:, None, :] * np.maximum(0, np.cos(ang[:, None, :] - EYES[None, :, None])) * valid[:, None, :]
    return br.max(2) if P.shape[1] else np.zeros((len(pos), 2))


# ---------------------------------------------------------------- one generation
def generation(G, seed, secs=90.0, body='legs', plast=True, kb=2, record=False, rec_every=5, scen='open'):
    rng = np.random.default_rng(seed); S = len(G); steps = int(secs / DT)
    bo, pits, fside = make_world(rng, scen); Rw = np.eye(2)
    if scen == 'sweep':                                   # v5 (owner 09:19): scramble the direction each generation: rotate by k x 90 degrees, maybe mirror
        k = int(rng.integers(4)); c_, s_ = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2); Rw = np.round(np.array([[c_, -s_], [s_, c_]]) @ np.diag([1.0, rng.choice([-1.0, 1.0])]))
        bo = bo.copy(); pits = pits.copy(); bo[:, :2] = bo[:, :2] @ Rw.T; pits[:, :2] = pits[:, :2] @ Rw.T
    food = np.array([free_points(rng, bo, pits, 1, where=fside)[0] for _ in range(40)])
    obs_all = np.concatenate([bo, pits])                                         # what antennae feel
    start = free_points(rng, bo, pits, S, margin=3.0, where=(lambda p: (Rw.T @ p)[0] < -6) if scen == 'sweep' else None)    # canonical x = world point rotated back
    fronts = sweep_fronts if scen == 'sweep' else None
    bt_ = body_traits(G); size2 = bt_['size'] ** 2
    emax = EMAX * size2; drain = DRAIN * (0.5 * size2 + 0.5 * bt_['legl'].mean(1) / LEG); dmg_rate = BITE_DMG * size2
    hoff = bt_['blen'] / 2 + 0.1; rcol = 0.8 * bt_['size']
    B = BatchCrawler(S, hip=bt_['hip'], L=bt_['legl']); B.belly_w = BELLY * size2; B.pos = start.copy(); B.th = rng.uniform(-np.pi, np.pi, S); B.a = rng.uniform(-0.1, 0.1, (S, NLEG))
    L = BatchLegGain(blk(G, 'legs'), B.side, rng); leg, bd = B.obs(np.zeros((S, 3)), np.zeros(S, bool))
    pos, th = B.pos.copy(), B.th.copy(); cdot = np.zeros(S)
    W1 = np.stack([blk(G, f'g1_{r}') for r in range(NG_H)], 1)                  # (S, 8, 13)
    W2 = np.stack([blk(G, f'g2_{r}') for r in range(NG_OUT)], 1).copy()         # (S, 9, 9)  plastic
    W2_0 = W2.copy()
    pl = blk(G, 'plast'); eta = np.exp(pl[:, 0]) * plast; sig = np.clip(np.exp(pl[:, 1]), 0.01, 1.0)
    sk = {nm: blk(G, f'sk_{nm}') for nm, _ in SKILLS}
    Fw = sk['forage']; fH = np.zeros((S, HF))
    alive = np.ones(S, bool); En = 0.5 * emax; gained = np.zeros(S); t_alive = np.zeros(S); cause = np.array([''] * S, dtype=object)
    touch = np.zeros((S, 3)); ear = np.zeros((S, 2)); wslow = None; pain = np.zeros(S); hunger_t = np.zeros(S)
    chirp = rng.uniform(0, 0.6, S); elig = np.zeros_like(W2); rbase = np.zeros(S); Eprev = En.copy()
    u = np.zeros(S); bite = np.zeros(S, bool); noise = np.zeros((S, NG_OUT)); gsum = np.zeros((S, NK)); nbrain = np.zeros(S)
    kills = np.zeros(S, int); eaten = np.zeros(S, int); bites = np.zeros(S); lam = np.exp(-kb * DT / 2.0)
    corpses = np.zeros((0, 2)); rec = []; events = []; pushed_s = np.zeros(S); fear_tr = np.zeros(S)
    if scen == 'sweep': dmg_rate = dmg_rate * SWEEP_BITE; drain = drain * SWEEP_DRAIN   # v4 (owner 08:52): starving takes longer    # sweep v3: bites are 4x weaker, so the crowded start is not an instant massacre
    for t in range(steps):
        tt = t * DT
        # ---- senses + brain every kb steps
        if t % kb == 0:
            ap = pos[alive] if alive.any() else np.zeros((0, 2))
            df = food[None, :, :] - pos[:, None, :]; dfd = np.hypot(df[..., 0], df[..., 1]); jf = dfd.argmin(1); Tf = food[jf]
            if len(corpses):
                dc = np.hypot(*(corpses[None] - pos[:, None]).transpose(2, 0, 1)); jc = dc.argmin(1)
                closer = dc[np.arange(S), jc] < dfd[np.arange(S), jf]; Tf = np.where(closer[:, None], corpses[jc], Tf)
            dS = pos[None, :, :] - pos[:, None, :]; dd = np.hypot(dS[..., 0], dS[..., 1]); np.fill_diagonal(dd, np.inf); dd[:, ~alive] = np.inf
            weak = En[None, :] < 0.8 * En[:, None]; strong = En[None, :] > 1.25 * En[:, None]
            dw = np.where(weak, dd, np.inf); jw = dw.argmin(1); hasw = np.isfinite(dw[np.arange(S), jw])
            ds = np.where(strong & (dd < 25), dd, np.inf); js = ds.argmin(1); hass = np.isfinite(ds[np.arange(S), js])
            if t % 10 == 0: nob = near_cache(pos, obs_all, ANTL + 8.0); nbo = near_cache(pos, bo, 8.0)   # 10 steps x 0.2 m/step max < 8 m margin
            ant = ray_ant_local(pos, th, ANT5, nob, 0.8 * RB)
            x = np.zeros((NK, S, NI))
            x[0, :, 0:3] = look(pos, th, Tf, np.ones(S, bool))
            x[1, :, 0:3] = look(pos, th, pos[jw], hasw)
            Xd, hasd = pos[js].copy(), hass.copy()
            if fronts is not None:                                   # the moving walls are felt as danger (flee skill, danger eyes, fear)
                fl, fr = fronts(tt); qc = pos @ Rw; dl, dr = qc[:, 0] - fl, fr - qc[:, 0]; wl = dl <= dr; dw = np.where(wl, dl, dr)
                wp = np.stack([np.where(wl, fl, fr), qc[:, 1]], 1) @ Rw.T; use = (dw < 25) & (~hasd | (dw < ds[np.arange(S), js]))
                Xd = np.where(use[:, None], wp, Xd); hasd = hasd | use
            x[2, :, 3:6] = look(pos, th, Xd, hasd)
            x[3, :, 6:11] = ant; x[3, :, 13:16] = touch
            x[4, :, 6:11] = ant; x[4, :, 13:16] = touch
            x[5, :, 16:18] = ear
            dfood = np.hypot(*(Tf - pos).T); v = np.exp(-dfood / 15.0); wslow = v.copy() if wslow is None else wslow + (v - wslow) * kb * DT / 1.0
            x[6, :, 18] = v; x[6, :, 19] = np.clip(10 * (v - wslow), -1, 1)
            turns = np.zeros((S, NK))
            for k, (nm, _) in enumerate(SKILLS[:-1]):
                th_ = sk[nm]; i = H6 * NI
                h = np.tanh(np.einsum('shi,si->sh', th_[:, :i].reshape(S, H6, NI), x[k]) + th_[:, i:i + H6])
                turns[:, k] = np.tanh(np.einsum('sh,sh->s', th_[:, i + H6:i + 2 * H6], h) + th_[:, -2])
            # forage (recurrent): food eyes, danger eyes, 3 antennae, hunger, fear
            Pf = np.concatenate([food[None].repeat(S, 0), corpses[None].repeat(S, 0)], 1) if len(corpses) else food[None].repeat(S, 0)
            ef = eye15(pos, th, Pf, np.ones(Pf.shape[:2], bool)); ed = eye15(pos, th, pos[None].repeat(S, 0), strong & (dd < np.inf))
            if fronts is not None: ed = np.maximum(ed, eye15(pos, th, Xd[:, None, :], hasd[:, None]))
            hunger = np.clip(1 - En / emax * 1.5, 0, 1)
            fnow = np.maximum(pain, ed.max(1))
            if fronts is not None: fnow = np.maximum(fnow, np.where(dw < 15, 1 - dw / 15, 0.0))   # sweep v4 (owner 08:53): the wall frightens like a chasing predator, from any direction
            fear_tr = np.maximum(fear_tr * (1 - kb * DT / 3.0), fnow); fear = fear_tr                # fear fades over 3 s, as in forage.py
            xf = np.concatenate([ef, ed, ray_ant_local(pos, th, ANT3, nob, 0.8 * RB), hunger[:, None], fear[:, None]], 1)
            i = HF * 9; Wf = Fw[:, :i].reshape(S, HF, 9); Uf = Fw[:, i:i + HF * HF].reshape(S, HF, HF); bf = Fw[:, i + HF * HF:i + HF * HF + HF]
            vf = Fw[:, i + HF * HF + HF:i + HF * HF + 2 * HF]; cf = Fw[:, -1]
            fH = np.tanh(np.einsum('shi,si->sh', Wf, xf) + np.einsum('shk,sk->sh', Uf, fH) + bf); turns[:, NK - 1] = np.tanh(np.einsum('sh,sh->s', vf, fH) + cf)
            # gate
            gi = np.stack([hunger, fear, x[1, :, 2], x[0, :, 2], ear.max(1), ant.max(1), touch.max(1), pain, En / EMAX,
                           x[2, :, 2], v, np.ones(S)], 1)
            gi[:, 8] = En / emax
            gh = np.tanh(np.einsum('shi,si->sh', W1[:, :, :NG_IN], gi) + W1[:, :, NG_IN])
            ghb = np.concatenate([gh, np.ones((S, 1))], 1)
            # learning step for the previous decision (reward = energy change since then)
            r = (En - Eprev) / 5.0; Eprev = En.copy()
            if plast and t > 0:
                W2 += (eta * (r - rbase) * alive)[:, None, None] * elig; np.clip(W2, -6, 6, out=W2)
            rbase = 0.95 * rbase + 0.05 * r
            noise = rng.standard_normal((S, NG_OUT)) * sig[:, None]
            out = np.einsum('soh,sh->so', W2, ghb) + noise
            elig = lam * elig + noise[:, :, None] * ghb[:, None, :]
            gw = np.exp(out[:, :NK] - out[:, :NK].max(1, keepdims=True)); gw /= gw.sum(1, keepdims=True)
            u = (gw * turns).sum(1); bite = out[:, NK] > 0
            gsum += gw * alive[:, None]; nbrain += alive
        # ---- move
        if body == 'legs':
            B.pos, B.th = pos, th; leg, bd = B.step(L.act(leg, bd, u), alive); pos, th = B.pos.copy(), B.th.copy()
        else:
            cdot += (u - cdot) * DT / TAU; ac = np.abs(cdot); th = th + np.sign(cdot) * np.interp(ac, CMD, YAW) * DT * alive
            pos = pos + (np.interp(ac, CMD, SPD) * DT * alive)[:, None] * np.stack([np.cos(th), np.sin(th)], 1)
        # boulders (nearest one pushes out), touch patches as skills.update
        vv = pos[:, None, :] - nbo[:, :, :2]; dist = np.hypot(vv[..., 0], vv[..., 1]); j = np.argmin(dist - nbo[:, :, 2], 1); ar = np.arange(S)
        bj = nbo[ar, j]; dj = dist[ar, j]; hit = (dj < bj[:, 2] + RB) & alive
        nrm = vv[ar, j] / np.maximum(dj, 1e-9)[:, None]
        pos = np.where(hit[:, None], bj[:, :2] + nrm * (bj[:, 2] + RB)[:, None], pos)
        cdir = np.arctan2(-nrm[:, 1], -nrm[:, 0]); touch = touch * (1 - DT / 0.5)
        touch = np.where(hit[:, None], np.maximum(touch, np.maximum(0, np.cos(cdir[:, None] - th[:, None] - PATCH[None]))), touch)
        # spiders push each other apart (bodies as discs of radius 0.8)
        dS = pos[None, :, :] - pos[:, None, :]; dd2 = np.hypot(dS[..., 0], dS[..., 1]) + np.eye(S) * 99; rr = rcol[:, None] + rcol[None, :]
        ov = (dd2 < rr) & alive[None, :] & alive[:, None]
        if ov.any():
            push = -(np.where(ov, (rr - dd2) / 2, 0)[..., None] * dS / np.maximum(dd2, 1e-9)[..., None]).sum(1); pos = pos + push * alive[:, None]
        pos = np.clip(pos, -HALF, HALF)
        if fronts is not None:                                       # the walls push (owner 08:45: "they should be pushed, not killed")
            fl, fr = fronts(tt); qc = pos @ Rw; pl, pr_ = qc[:, 0] < fl + RB, qc[:, 0] > fr - RB
            qc[:, 0] = np.clip(qc[:, 0], fl + RB, fr - RB); pos = qc @ Rw.T; pw = (pl | pr_) & alive; pushed_s += DT * pw
            wdir = np.arctan2(*(np.stack([np.where(pl, -1.0, 1.0), np.zeros(S)], 1) @ Rw.T)[:, ::-1].T)     # world direction from the body to the wall
            touch = np.where(pw[:, None], np.maximum(touch, np.maximum(0, np.cos(wdir[:, None] - th[:, None] - PATCH[None]))), touch)
        # ears: footfall chirps of every other living spider (skills.update with many sources)
        dS = pos[None, :, :] - pos[:, None, :]; dd = np.hypot(dS[..., 0], dS[..., 1]); on = (((tt + chirp) % 0.6) < 0.15) & alive
        brg = np.arctan2(dS[..., 1], dS[..., 0]) - th[:, None]
        a = (on[None, :] / (1 + dd / EARD))[..., None] * (0.3 + 0.7 * np.maximum(0, np.cos(brg[..., None] - EARS[None, None])))
        a[np.arange(S), np.arange(S)] = 0; ear = np.maximum(ear * (1 - DT / 0.4), a.max(1))
        # eating, biting, energy
        head = pos + hoff[:, None] * np.stack([np.cos(th), np.sin(th)], 1)
        dfh = np.hypot(*(food[None] - head[:, None]).transpose(2, 0, 1)); jf = dfh.argmin(1)
        for s in np.nonzero(alive & (dfh[np.arange(S), jf] < EAT))[0]:
            if np.hypot(*(food[jf[s]] - head[s])) < EAT:
                g = min(FOOD_E, emax[s] - En[s]); En[s] += g; gained[s] += FOOD_E; eaten[s] += 1
                food[jf[s]] = free_points(rng, bo, pits, 1, where=fside)[0]; events.append((t, 'eat', int(s)))
        if len(corpses):
            dch = np.hypot(*(corpses[None] - head[:, None]).transpose(2, 0, 1)); keep = np.ones(len(corpses), bool)
            for s in np.nonzero(alive)[0]:
                c = np.nonzero(keep & (dch[s] < EAT))[0]
                if len(c): keep[c[0]] = False; En[s] = min(emax[s], En[s] + CORPSE_E); gained[s] += CORPSE_E; events.append((t, 'scavenge', int(s)))
            corpses = corpses[keep]
        pain = pain * (1 - DT / 1.0)
        bt = bite & alive
        if bt.any():
            dh = np.hypot(*(pos[None] - head[:, None]).transpose(2, 0, 1)); np.fill_diagonal(dh, np.inf); dh[:, ~alive] = np.inf
            jt = dh.argmin(1)
            for s in np.nonzero(bt)[0]:
                En[s] -= BITE_COST * DT; bites[s] += DT
                if dh[s, jt[s]] < BITE_R + rcol[jt[s]] - 0.8:
                    q = jt[s]; dmg = min(dmg_rate[s] * DT, max(En[q], 0)); En[q] -= dmg; En[s] = min(emax[s], En[s] + BITE_GAIN * dmg); gained[s] += BITE_GAIN * dmg; pain[q] = 1.0
                    if En[q] <= 0 and alive[q]:
                        alive[q] = False; cause[q] = 'eaten'; kills[s] += 1; corpses = np.concatenate([corpses, pos[q][None]]); events.append((t, 'kill', int(s), int(q)))
        En -= drain * DT * alive
        starved = alive & (En <= 0); cause[starved] = 'starved'; alive &= ~starved
        for q in np.nonzero(starved)[0]: corpses = np.concatenate([corpses, pos[q][None]]); events.append((t, 'starve', int(q)))
        dp = np.hypot(*(pits[None, :, :2] - pos[:, None]).transpose(2, 0, 1)); fell = alive & (dp < pits[None, :, 2]).any(1)
        cause[fell] = 'pit'; alive &= ~fell

        for q in np.nonzero(fell)[0]: events.append((t, 'pit', int(q)))
        t_alive += DT * alive
        if record and t % rec_every == 0:
            rec.append(dict(fronts=(fronts(tt) if fronts is not None else None), t=tt, pos=pos.copy(), th=th.copy(), alive=alive.copy(), E=En.copy(), bite=(bite & alive).copy(), food=food.copy(), corpses=corpses.copy(),
                            feet=(B.feet().copy() if body == 'legs' else None), grip=(B.grip() if body == 'legs' else None), gw=gw.copy() if t > 0 else None))
        if not alive.any(): break
    if scen == 'sweep' and FITW == 'survive':
        fit = t_alive + 0.1 * gained + 60.0 * alive     # sweep v2: surviving both walls is what counts (v1 = default score: spiders killed each other before 10 s)
    else:
        fit = t_alive + 0.5 * gained
    stats = dict(fit=fit, t_alive=t_alive, gained=gained, kills=kills, eaten=eaten, bites=bites, cause=cause, gate=gsum / np.maximum(nbrain, 1)[:, None],
                 pushed=pushed_s, eta=eta, sig=sig, dW2=np.abs(W2 - W2_0).mean((1, 2)), body=bt_)
    stats['R'] = Rw
    if record: stats.update(rec=rec, bo=bo, pits=pits, events=events)
    return stats


# ---------------------------------------------------------------- evolution
def breed(top, rng, n):
    kids = []
    for _ in range(n):
        i, j = rng.choice(len(top), 2, replace=False); c = top[i].copy()
        for name, (a, b) in BLOCKS.items():
            if rng.uniform() < 0.5: c[a:b] = top[j][a:b]
        for name, (a, b) in BLOCKS.items():
            c[a:b] += rng.standard_normal(b - a) * MUT[name.split('_')[0]]
        kids.append(c)
    return np.array(kids)


def main():
    seed, gens, pop, secs = int(E('SEED', '1')), int(E('GENS', '2000')), int(E('POP', '30')), float(E('SECS', '90'))
    body, plast, kb, tag = E('BODY', 'legs'), int(E('PLAST', '1')), int(E('KB', '2')), E('TAG', '')
    scen, islands, mig = E('SCEN', 'open'), [x for x in E('ISLANDS', '').split(',') if x], int(E('MIG', '25'))
    name = f'arena_{body}_p{plast}_{seed}{tag}' if scen == 'open' and not islands else f'isl_{scen}_p{plast}_{seed}{tag}'
    idir = f'{HERE}/runs/arena/islands_{seed}{tag}'; os.makedirs(idir, exist_ok=True); os.makedirs(f'{HERE}/runs/arena', exist_ok=True); os.makedirs(f'{HERE}/results/arena', exist_ok=True)
    ck = f'{HERE}/runs/arena/{name}_last.npz'; logf = f'{HERE}/results/arena/{name}.jsonl'
    rng = np.random.default_rng(seed + 4242)
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); P = z['pop']; g0 = int(z['gen']) + 1; rng.bit_generator.state = z['rng'].item(); print('resume', name, 'at gen', g0, flush=True)
    else:
        if E('INIT'): P = np.load(E('INIT'))['pop'][:pop]
        else:
            base = seed_genome(rng); P = np.array([base + np.concatenate([rng.standard_normal(NGENE)]) * np.concatenate(
                [np.full(b - a, MUT[nm.split('_')[0]]) for nm, (a, b) in BLOCKS.items()]) for _ in range(pop)])
            for s in range(pop):
                for r in range(NG_H): a, b = BLOCKS[f'g1_{r}']; P[s, a:b] = rng.standard_normal(b - a) * 0.5
                for r in range(NG_OUT): a, b = BLOCKS[f'g2_{r}']; P[s, a:b] = rng.standard_normal(b - a) * 0.5
                a, b = BLOCKS['body']; P[s, a:b] = rng.standard_normal(b - a) * 0.15            # start with varied bodies
        g0 = 0
        json.dump(dict(scen=scen, islands=islands, mig=mig, seed=seed, gens=gens, pop=pop, secs=secs, body=body, plast=plast, kb=kb, ngene=NGENE, skills=SKILLS), open(logf.replace('.jsonl', '_config.json'), 'w'))
    t0 = time.time()
    for gen in range(g0, gens):
        st = generation(P, seed * 1_000_003 + gen + 7919 * (islands.index(scen) if scen in islands else 0), secs, body, bool(plast), kb, scen=scen)
        order = np.argsort(-st['fit']); top = P[order[:3]]
        causes = {c: int((st['cause'] == c).sum()) for c in ('starved', 'eaten', 'pit', 'wall', '')}
        row = dict(wall=causes['wall'], pushed_s=float(st['pushed'].mean()), scen=scen, gen=gen, best=float(st['fit'].max()), top3=float(st['fit'][order[:3]].mean()), mean=float(st['fit'].mean()),
                   alive_s=float(st['t_alive'].mean()), survivors=causes[''], starved=causes['starved'], eaten=causes['eaten'], pit=causes['pit'],
                   kills=int(st['kills'].sum()), food=int(st['eaten'].sum()), bite_s=float(st['bites'].mean()),
                   gate=dict(zip([s for s, _ in SKILLS], np.round(st['gate'].mean(0), 3).tolist())),
                   gate_top3=dict(zip([s for s, _ in SKILLS], np.round(st['gate'][order[:3]].mean(0), 3).tolist())),
                   body_top3={k: np.round(st['body'][k][order[:3]].mean(0), 3).tolist() for k in ('size', 'blen', 'wid', 'legl')},
                   body_mean={k: np.round(st['body'][k].mean(0), 3).tolist() for k in ('size', 'blen', 'wid', 'legl')},
                   eta=float(np.median(st['eta'])), sig=float(np.median(st['sig'])), dW2=float(st['dW2'].mean()), secs=round(time.time() - t0, 1))
        open(logf, 'a').write(json.dumps(row) + '\n')
        print(f"gen {gen:5d} best {row['best']:6.1f} top3 {row['top3']:6.1f} mean {row['mean']:6.1f} alive {row['alive_s']:5.1f}s surv {causes['']:2d} "
              f"starve {causes['starved']:2d} eaten {causes['eaten']:2d} pit {causes['pit']:2d} kills {row['kills']:2d} food {row['food']:3d} "
              f"eta {row['eta']:.3f} size {np.mean(row['body_top3']['size']):.2f} legs {np.mean(row['body_top3']['legl']):.2f} {row['secs']:.0f}s", flush=True)
        if islands and (gen + 1) % mig == 0:
            # cross-pollination (owner 05:05): every MIG generations each island posts its top 3; the next population is the
            # local top 3 + the best of each other island + children of (a local parent, a parent from the local top 3 or any migrant)
            np.savez(f'{idir}/{scen}_g{gen}.npz', top=top, fit=st['fit'][order[:3]])
            others = [x for x in islands if x != scen]; got = {}; t1 = time.time()
            while len(got) < len(others) and time.time() - t1 < 3600:
                for x in others:
                    f = f'{idir}/{x}_g{gen}.npz'
                    if x not in got and os.path.exists(f):
                        try: got[x] = np.load(f)['top']
                        except Exception: pass
                if len(got) < len(others): time.sleep(5)
            mig_in = [got[x] for x in others if x in got]; best_in = np.array([m[0] for m in mig_in]).reshape(-1, NGENE)
            pool = np.concatenate([top] + mig_in) if mig_in else top
            kids = []
            for _ in range(pop - 3 - len(best_in)):
                c = breed(np.stack([top[rng.integers(3)], pool[rng.integers(len(pool))]]), rng, 1)[0] if len(pool) > 3 else breed(top, rng, 1)[0]
                kids.append(c)
            P = np.concatenate([top, best_in, np.array(kids)])
            open(logf, 'a').write(json.dumps(dict(scen=scen, gen=gen, migration=sorted(got))) + '\n')
        else:
            P = np.concatenate([top, breed(top, rng, pop - 3)])
        np.savez(ck, pop=P, gen=gen, rng=np.array(rng.bit_generator.state, dtype=object))
        if gen % 50 == 0 or gen == gens - 1: np.savez(f'{HERE}/runs/arena/{name}_g{gen}.npz', pop=P, gen=gen)


if __name__ == '__main__':
    if E('CHECK'): print(check())
    else: main()
