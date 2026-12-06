"""Touch then grab (owner 2026-12-05: "Let's do 5 then", the coordinator's suggestion 5: feed the still tentacle's touch-school guess,
where it is touched and the object's shape and size, into the redesigned-muscle grab controller, so it grabs by what it feels).

World: the 8-segment tentacle with the redesigned muscles (set point 2.4, strength 3.0) hangs still. A hand presses an object into it
exactly as in the touch school (tenttouch.py, double press: segments 1-5, round / square / long, size 3-15 cm, squeeze 4-25 mm).
  1. feel (1.8 s, the tentacle does not move): the touch-school brain reads the 90 skin readings and guesses where (segment, place
     along it, side), shape and size. This is the touch school's own world, so its guesses are in the range it was trained on.
  2. wrap (TA = 1 s): the hand keeps the object where it was pressed (it rests against the arm's hard core) and the arm acts.
  3. let go (TB = 2 s): the object is free and falls unless the arm holds it.
Suckers are off: with them on, one sucker on the touched segment holds the 0.1 kg object with no need to know anything (the plain
contact sense already says which segment). So the arm has to hold it by its shape: a hook or a cradle under it.
Held = the object's centre ends less than 10 cm below where it was let go. Caught = it still rests on the arm at the end and has
fallen less than 50 cm (it dropped into the hook).

Arms (relative, local terms throughout; the cognition lesson):
  rule      the exact local rule, no learning: every joint below the object curls towards the touched side (joints above it and
            at it stay straight), with a co-contracted muscle pair set to the angle. Fed with
              true   the true touch (upper bound)
              guess  the touch school's guess
              none   no touch school: segment from the plain contact sense (which segment feels force), side unknown (a coin), size
                     the training median
  cell      the reach cell (tskill_reach_<s>_musc_eye_radial_scratch_m24) with 6 new sockets (zero weights at the start), trained
            by ES on this task. The sockets: where the touch is relative to this segment, side, size, shape (3). The nerve's
            tip-minus-target points at the object's estimated centre. FEEL = true | guess | none (none: sockets and nerve target 0).
  python tentfeel.py bank            touch samples + skin -> runs/feel_bank.npz; touch-school guesses per seed -> runs/feel_guess_<s>.npz
  python tentfeel.py design          the rule's settings searched on 60 true touches -> results/feel/feel_design.json
  python tentfeel.py rule            the rule with true / guess / none on the 300 test touches, 3 touch-school seeds -> results/feel/feel_rule.json
  FEEL=guess SEED=1 python tentfeel.py train     the cell -> runs/tfeel_<feel>_<seed>.npz, results/feel/tfeel_<feel>_<seed>.json
"""
import os, sys, json, time
for k, v in dict(PRESS='2', MUSC='1', MUSCTH='2.4', MUSCG='3.0', EYE='1', NREL='1', TPER='3', OMP_NUM_THREADS='1').items(): os.environ.setdefault(k, v)
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentacle as tt
import tenttouch as tc
E = os.environ.get
N = int(E('NSEG', '8')); SL, L = tt.LENGTH / N, tt.LENGTH   # NSEG=16 (owner 2026-12-06: "More and shorter segments")
SUF = '' if N == 8 else f'_n{N}'
SEGS = tuple(k for k in range(N) if 0.2 - 1e-9 <= k * SL < 1.2 - 1e-9)   # the touched stretch, 0.2-1.2 m below the ceiling (segments 1-5 of 8)
TICK, DTT = 10, 0.02
TA, TB = float(E('TA', '1.0')), float(E('TB', '2.0'))
MASS = float(E('MASS', '0.1'))
SCORE2 = int(E('SCORE2', '0'))   # 1 (2026-12-06): going more than 50 cm up costs like falling (no catapult)
OUT = f'{HERE}/results/feel'
NTRAIN, NTEST = 2000, 300
MEDSIZE = 0.09


# ---------------------------------------------------------------- the world
def core_x(shape, size, rot, side, zc):
    """object centre |x| at which it presses 1 mm into the arm's hard core (the capsules, no skin): the hand keeps it pressed, so the plain
    contact sense feels it"""
    zz = np.linspace(0, L, 1601); rr = tt.radii(N)[np.minimum((zz / SL).astype(int), N - 1)]; lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if tc.sdf(shape, size, rot, side * mid, zc, side * rr, zz).min() > -0.001: hi = mid
        else: lo = mid
    return hi


def obj_geom(shape, size, rot):
    c = 'contype="2" conaffinity="1" condim="3" friction="1 0.01 0.001" rgba="0.3 0.7 0.3 1"'
    if shape == 0: return f'<geom name="obj" type="cylinder" size="{size:.4f} 0.05" euler="1.5708 0 0" mass="{MASS}" {c}/>'
    if shape == 1: return f'<geom name="obj" type="box" size="{size:.4f} 0.05 {size:.4f}" euler="0 {rot:.4f} 0" mass="{MASS}" {c}/>'
    ux, uz = size * np.cos(rot), -size * np.sin(rot)
    return f'<geom name="obj" type="capsule" fromto="{-ux:.4f} 0 {-uz:.4f} {ux:.4f} 0 {uz:.4f}" size="{0.5 * size:.4f}" mass="{MASS}" {c}/>'


class FeelWorld:
    def __init__(self, p):
        """p: one touch (shape index, size, rot, seg, along, side)"""
        self.p = p; zc = (p['seg'] + p['along']) * SL; hx = core_x(p['shape'], p['size'], p['rot'], p['side'], zc)
        self.obj0 = np.array([p['side'] * hx, tt.BASEZ - zc])
        xs = tt.xml(N, muscles=True, floor=True).replace('</worldbody>', f'<body name="obj" pos="{self.obj0[0]:.5f} 0 {self.obj0[1]:.5f}"><freejoint name="oj"/>{obj_geom(p["shape"], p["size"], p["rot"])}</body></worldbody>')
        T = tt.Tentacle.__new__(tt.Tentacle); T.n, T.na, T.sl = N, 2 * N, SL; T.m = mujoco.MjModel.from_xml_string(xs); T.d = mujoco.MjData(T.m)
        T.gid = np.array([mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, f'g{k}') for k in range(N)])
        T.bid = np.array([mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_BODY, f's{k}') for k in range(N)])
        self.T = T; T.reset(); self.ob = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_BODY, 'obj'); self.og = mujoco.mj_name2id(T.m, mujoco.mjtObj.mjOBJ_GEOM, 'obj')
        jn = T.m.body_jntadr[self.ob]; self.qa, self.va = T.m.jnt_qposadr[jn], T.m.jnt_dofadr[jn]; self.q0 = T.d.qpos[self.qa:self.qa + 7].copy()
        self.gidx = {g: k for k, g in enumerate(T.gid)}

    def held_by_hand(self):
        T = self.T; T.d.qpos[self.qa:self.qa + 7] = self.q0; T.d.qvel[self.va:self.va + 6] = 0.0; mujoco.mj_forward(T.m, T.d)

    def senses(self):
        T = self.T; q, v = T.d.qpos[:N], T.d.qvel[:N]; a = np.cumsum(q); P = T.points()
        touch = np.zeros(N) if T.d.ncon == 0 else np.tanh(T.touch() / 5)
        return np.stack([q / tt.JMAX, np.tanh(v / 5), np.sin(a), np.cos(a), touch, np.zeros(N)], 1), P

    def contacts(self):
        T = self.T; ks = set()
        for c in T.d.contact[:T.d.ncon]:
            if c.geom1 == self.og and c.geom2 in self.gidx: ks.add(self.gidx[c.geom2])
            if c.geom2 == self.og and c.geom1 in self.gidx: ks.add(self.gidx[c.geom1])
        return ks


def episode(p, ctl, record=False):
    W = FeelWorld(p); T = W.T; na, nb = int(TA / DTT), int(TB / DTT); z0 = W.obj0[1]; drop = np.zeros(nb); nseg = np.zeros(nb); tr = []; act = 0.0
    for t in range(na + nb):
        own, P = W.senses(); a = ctl(W, own, P, t); act += float(np.mean(a ** 2)); T.step(a, np.zeros(N), TICK)
        if t < na: W.held_by_hand()
        else: drop[t - na] = z0 - T.d.xpos[W.ob][2]; nseg[t - na] = len(W.contacts())
        if record: tr.append((T.points().copy(), T.d.xpos[W.ob][[0, 2]].copy(), T.d.xmat[W.ob].reshape(3, 3)[[0, 2]][:, [0, 2]].copy()))
    # 2026-12-06: held = the arm touches the object in the last 0.2 s and it ends less than 10 cm below where it was let go (lifting it
    # is fine). The first version did not ask for the touch, and the 16-segment cells learned to fling the object over the ceiling (a
    # catapult: the arm presses into the hand-held object, and the push is released at let-go); a flung object counted as "not below".
    touch_end = bool(nseg[-10:].max() > 0); held = bool(drop[-1] < 0.10 and touch_end); caught = bool(nseg[-1] > 0 and drop[-1] < 0.5)
    launched = bool(z0 - drop.min() > tt.BASEZ + 0.1)   # the object went above the ceiling: the arm cannot be holding it
    dd = np.maximum(drop, 0) + (np.maximum(-drop - 0.5, 0) if SCORE2 else 0)   # SCORE2: going up more than 50 cm counts like falling
    score = -np.clip(dd, 0, 1).mean() / 0.5 + 0.2 * (np.minimum(nseg, 3) / 3).mean() - 0.01 * act / (na + nb)
    out = dict(score=float(score), held=held, caught=caught, launched=launched, drop_end=float(drop[-1]), touching_end=bool(nseg[-1] > 0))
    if record: out['trace'] = tr; out['world'] = W
    return out


# ---------------------------------------------------------------- the touch: bank of touches, their skin, and the touch school's guesses
def _make(args):
    lo, hi, seed = args; rng = np.random.default_rng(seed); S, Pp = [], []
    for _ in range(lo, hi):
        p = tc.sample(rng, N, SEGS); sk, lab = tc.episode(**p, rng=rng); S.append(sk.astype(np.float32))
        Pp.append(dict(shape=lab['shape'], size=p['size'], rot=p['rot'], seg=p['seg'], along=p['along'], side=p['side'], depth=p['depth']))
    return np.array(S), Pp


def bank():
    from multiprocessing import Pool
    tot = NTRAIN + NTEST; jobs = [(i, min(i + 250, tot), 77_000 + i) for i in range(0, tot, 250)]
    with Pool(4) as pool: out = pool.map(_make, jobs)
    S = np.concatenate([s for s, _ in out]); Pp = sum([p for _, p in out], [])
    np.savez_compressed(f'{HERE}/runs/feel_bank{SUF}.npz', skin=S, **{k: np.array([q[k] for q in Pp]) for k in Pp[0]}); print('bank', S.shape, flush=True)
    import torch; torch.set_num_threads(4)
    for s in (1, 2, 3):
        net = tc.Brain(); net.load_state_dict(torch.load(f'{HERE}/runs/ttouch2{SUF}_shared_{s}.pt')); net.eval(); G = {k: [] for k in ('seg', 'along', 'side', 'shape', 'pshape', 'size')}
        with torch.no_grad():
            for i in range(0, len(S), 500):
                w, att, what, img = net(torch.from_numpy(S[i:i + 500])); ps = w[..., 0].argmax(1); ar = torch.arange(len(ps))
                G['seg'] += ps.tolist(); G['along'] += torch.sigmoid(w[ar, ps, 1]).tolist(); G['side'] += torch.where(w[ar, ps, 2] > 0, 1, -1).tolist()
                G['pshape'] += torch.softmax(what[:, :3], 1).tolist(); G['shape'] += what[:, :3].argmax(1).tolist(); G['size'] += torch.exp(what[:, 3]).tolist()
        G = {k: np.array(v) for k, v in G.items()}; np.savez(f'{HERE}/runs/feel_guess{SUF}_{s}.npz', **G); te = slice(NTRAIN, None); b = np.load(f'{HERE}/runs/feel_bank{SUF}.npz')
        print(f'touch school seed {s} on the test touches: segment {np.mean(G["seg"][te] == b["seg"][te]):.3f} side {np.mean(G["side"][te] == b["side"][te]):.3f} '
              f'shape {np.mean(G["shape"][te] == b["shape"][te]):.3f} size err {100 * np.mean(np.abs(G["size"][te] - b["size"][te])):.2f} cm', flush=True)


def load_bank(gseed):
    b = np.load(f'{HERE}/runs/feel_bank{SUF}.npz'); g = np.load(f'{HERE}/runs/feel_guess{SUF}_{gseed}.npz')
    true = [dict(shape=int(b['shape'][i]), size=float(b['size'][i]), rot=float(b['rot'][i]), seg=int(b['seg'][i]), along=float(b['along'][i]), side=int(b['side'][i])) for i in range(len(b['seg']))]
    guess = [dict(seg=int(g['seg'][i]), along=float(g['along'][i]), side=int(g['side'][i]), size=float(g['size'][i]), pshape=g['pshape'][i]) for i in range(len(b['seg']))]
    for q in true: q['pshape'] = np.eye(3)[q['shape']]
    return true, guess


def none_info(W):
    """no touch school: which segment feels force (the plain contact sense), side a coin, size the median, shape unknown"""
    f = W.T.touch(); k = int(np.argmax(f)) if f.max() > 0 else N // 2 - 1
    return dict(seg=k, along=0.5, side=int(np.random.default_rng(int(1e6 * W.p['rot'])).choice([-1, 1])), size=MEDSIZE, pshape=np.full(3, 1 / 3))


# ---------------------------------------------------------------- the exact local rule
def acts_for(qstar, W=None):
    """co-contracted muscle pair (activations summing to 1). Muscle torque = k MUSCTH (aR - aL) - k q (- damping), so with
    aR - aL = (q* + (gravity + spring torque) / k) / MUSCTH the joint settles at q* with its load carried (the design phase's gravity
    compensation, GCOMP); W=None: no compensation (rests at q* only without load)"""
    d = qstar / tt.MUSCTH
    if W is not None:
        T = W.T; k = -T.m.actuator_gainprm[:N, 1]; d = d + (T.d.qfrc_bias[:N] + T.m.jnt_stiffness[:N] * T.d.qpos[:N]) / (k * tt.MUSCTH)
    d = np.clip(d, -1, 1); return np.concatenate([(1 + d) / 2, (1 - d) / 2])


class Rule:
    """every joint whose top segment lies below the object's lowest point (estimated from the touch and size) curls towards the touched
    side by PHI; with BOTTOM=0 it curls every joint below the touched segment"""
    def __init__(self, info, phi=1.2, bottom=1, extent=1.0, m=8, gc=1):
        self.info, self.phi, self.bottom, self.ext, self.m, self.gc = info, phi, bottom, extent, m, gc; self.q = None

    def __call__(self, W, own, P, t):
        if self.q is None:
            I = self.info(W) if callable(self.info) else self.info; z = (I['seg'] + I['along']) * SL
            first = int(np.ceil((z + self.ext * I['size']) / SL)) if self.bottom else I['seg'] + 1   # joint j sits at depth j * SL
            first = min(max(first, I['seg'] + 1), N - 1); self.q = np.zeros(N); self.q[first:first + self.m] = -I['side'] * self.phi   # q > 0 swings towards -x
        return acts_for(self.q, W if self.gc else None)


def design():
    """the rule's settings on 120 true touches from the training part of the bank (the test touches are kept for the comparison)"""
    os.makedirs(OUT, exist_ok=True); true, _ = load_bank(1); idx = range(0, 120); res = {}
    for gc in ((0, 1) if N == 8 else (1,)):
        for m in sorted({max(1, N // 4), 3 * N // 8, N}):
            for phi in ((0.8, 1.2) if N == 8 else (0.4, 0.6, 0.8, 1.2)):
                for bottom, ext in ((0, 1.0), (1, 1.0), (1, 0.5)):
                    r = [episode(true[i], Rule(true[i], phi, bottom, ext, m, gc)) for i in idx]; key = f'gcomp{gc}_joints{m}_phi{phi}_bottom{bottom}_ext{ext}'
                    res[key] = float(np.mean([q['held'] for q in r])); print(key, res[key], flush=True)
    res['straight'] = float(np.mean([episode(true[i], lambda W, o, P, t: acts_for(np.zeros(N), W))['held'] for i in idx]))
    res['wrong_side'] = float(np.mean([episode(true[i], Rule(dict(true[i], side=-true[i]['side']), 1.2, 0, 1.0, 8, 1))['held'] for i in idx]))
    print('straight', res['straight'], 'wrong side', res['wrong_side'], flush=True); json.dump(res, open(f'{OUT}/feel_design{SUF}.json', 'w'), indent=1)


RULE = dict(phi=1.2, bottom=0, extent=1.0, m=8, gc=1)   # chosen by `design` (2026-12-05)
if N != 8: RULE = json.loads(E('RULE16', 'null')) or RULE   # set from feel_design_n16.json


def rule():
    """the chosen rule on the 300 test touches: true, guess (touch-school seeds 1-3), none; held, and held by shape / size / segment"""
    res = {}; te = range(NTRAIN, NTRAIN + NTEST)
    for gs in (1, 2, 3):
        true, guess = load_bank(gs)
        for arm, info in (('true', lambda i: true[i]), ('guess', lambda i: guess[i]), ('none', lambda i: none_info)):
            if arm == 'true' and gs > 1: continue
            r = [episode(true[i], Rule(info(i), **RULE)) for i in te]; h = np.array([q['held'] for q in r]); key = arm if arm == 'true' else f'{arm}_school{gs}'
            sh = np.array([true[i]['shape'] for i in te]); sz = np.array([true[i]['size'] for i in te]); sg = np.array([true[i]['seg'] for i in te])
            ok = np.array([guess[i]['side'] == true[i]['side'] for i in te]); oks = np.array([guess[i]['seg'] == true[i]['seg'] for i in te])
            res[key] = dict(held=float(h.mean()), caught=float(np.mean([q['caught'] for q in r])), launched=float(np.mean([q['launched'] for q in r])), by_shape=[float(h[sh == c].mean()) for c in range(3)], small_lt9cm=float(h[sz < 0.09].mean()), big=float(h[sz >= 0.09].mean()),
                            by_segment={int(k): float(h[sg == k].mean()) for k in SEGS})
            if arm == 'guess': res[key].update(held_when_side_right=float(h[ok].mean()), held_when_side_wrong=float(h[~ok].mean()) if (~ok).any() else None, side_right=float(ok.mean()),
                                               held_when_segment_right=float(h[oks].mean()), held_when_segment_wrong=float(h[~oks].mean()), segment_right=float(oks.mean()))
            print(key, json.dumps(res[key]), flush=True)
    json.dump(res, open(f'{OUT}/feel_rule{SUF}.json', 'w'), indent=1)


# ---------------------------------------------------------------- the learned cell: the reach cell plus 6 feel sockets
H, M, NI0, NO = 12, 3, 20, 9          # the m24 reach cell: own 6, neighbours 6, nerve 5, local 2 (zeroed, EYE=1), bias
NF = 6; NI = NI0 + NF                  # + where the touch is relative to me, side, size, shape (3)
NP = NI * H + H + NO * H + NO
FEEL = E('FEEL', 'guess')


def pad(theta0):
    W1 = theta0[:NI0 * H].reshape(H, NI0); return np.concatenate([np.insert(W1, [NI0 - 1] * NF, 0.0, axis=1).ravel(), theta0[NI0 * H:]])


def feel_inputs(I):
    """(n, 6) feel sockets and the nerve's tip-minus-target target (the object's estimated centre), from a touch (true or guessed)"""
    if I is None: return np.zeros((N, NF)), None
    z = (I['seg'] + I['along']) * SL; rel = np.clip((z - (np.arange(N) + 0.5) * SL) / 0.4, -2, 2)   # in units of 0.4 m (2 segments of 8), the same for any N
    F_ = np.zeros((N, NF)); F_[:, 0] = rel; F_[:, 1] = I['side']; F_[:, 2] = (np.log(I['size']) - np.log(MEDSIZE)) / 0.6; F_[:, 3:] = np.asarray(I['pshape']) - 1 / 3
    tgt = np.array([I['side'] * (tt.radii(N)[I['seg']] + I['size']), tt.BASEZ - z]); return F_, tgt


class FeelCell:
    def __init__(self, theta, I):
        self.theta = theta; self.F, self.tgt = feel_inputs(I); self.up = np.zeros((N, M)); self.down = np.zeros((N, M))

    def __call__(self, W, own, P, t):
        above = np.zeros((N, M)); below = np.zeros((N, M)); above[1:] = self.down[:-1]; below[:-1] = self.up[1:]
        nerve = np.zeros(5); nerve[4] = 1.0
        if self.tgt is not None: nerve[2:4] = (P[-1] - self.tgt) / L
        X = np.concatenate([own, above, below, np.repeat(nerve[None], N, 0), np.zeros((N, 2)), self.F, np.ones((N, 1))], 1)
        th = self.theta; i = NI * H; W1 = th[:i].reshape(H, NI); b1 = th[i:i + H]; j = i + H; W2 = th[j:j + NO * H].reshape(NO, H); b2 = th[j + NO * H:]
        o = np.tanh(np.tanh(X @ W1.T + b1) @ W2.T + b2); self.up, self.down = o[:, 3:3 + M], o[:, 3 + M:]
        return np.concatenate([(o[:, 0] + 1) / 2, (o[:, 1] + 1) / 2])


def info_for(feel, true, guess, i): return None if feel == 'none' else (true[i] if feel == 'true' else guess[i])


def test_cell(theta, feel, true, guess, idx):
    r = [episode(true[i], FeelCell(theta, info_for(feel, true, guess, i))) for i in idx]; h = np.array([q['held'] for q in r])
    sh = np.array([true[i]['shape'] for i in idx]); sz = np.array([true[i]['size'] for i in idx]); sd = np.array([true[i]['side'] for i in idx])
    return dict(held=float(h.mean()), caught=float(np.mean([q['caught'] for q in r])), launched=float(np.mean([q['launched'] for q in r])), score=float(np.mean([q['score'] for q in r])), by_shape=[float(h[sh == c].mean()) for c in range(3)],
                small_lt9cm=float(h[sz < 0.09].mean()), big=float(h[sz >= 0.09].mean()), side_plus=float(h[sd > 0].mean()), side_minus=float(h[sd < 0].mean()))


def train():
    seed, gens, pop, K = int(E('SEED', '1')), int(E('GENS', '200')), int(E('POP', '64')), int(E('K', '4')); feel = FEEL; name = f'tfeel_{feel}_{seed}{SUF}{E("TAG", "")}'
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(f'{OUT}/{name}.json'): print('exists', name); return
    true, guess = load_bank(seed); rng = np.random.default_rng(seed + 9300 + {'none': 0, 'guess': 10, 'true': 20}[feel])
    theta = pad(np.load(f'{HERE}/runs/tskill_reach_{seed}_musc_eye_radial_scratch_m24.npz')['theta']); nn = len(theta); assert nn == NP
    sigma, lr, b1, b2 = 0.1, 0.03, 0.9, 0.999; mom, v, hist, g0, t0 = np.zeros(nn), np.zeros(nn), [], 0, time.time(); ck = f'{HERE}/runs/{name}_last.npz'
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); theta, mom, v, g0, hist = z['theta'], z['mom'], z['v'], int(z['gen']), list(z['hist']); rng.bit_generator.state = z['rng'].item(); print('resumed at', g0, flush=True)
    cfg = dict(feel=feel, seed=seed, gens=gens, pop=pop, K=K, TA=TA, TB=TB, mass=MASS, nparams=nn, init=f'tskill_reach_{seed}_musc_eye_radial_scratch_m24 + {NF} zero sockets'); print(json.dumps(cfg), flush=True)
    ev = range(1900, 1964)   # fixed check touches from the training part
    for gen in range(g0, gens + 1):
        if gen % 10 == 0 and (not hist or hist[-1]['gen'] != gen):
            r = [episode(true[i], FeelCell(theta, info_for(feel, true, guess, i))) for i in ev]; hist.append(dict(gen=gen, score=float(np.mean([q['score'] for q in r])), held=float(np.mean([q['held'] for q in r]))))
            print(f'gen {gen:4d}  score {hist[-1]["score"]:7.3f}  held {hist[-1]["held"]:.2f}  {time.time() - t0:5.0f}s', flush=True)
        if gen == gens: break
        eps = rng.standard_normal((pop // 2, nn)); cand = np.concatenate([theta + sigma * eps, theta - sigma * eps]); tid = rng.integers(0, 1900, K)
        Fs = np.array([np.mean([episode(true[i], FeelCell(th, info_for(feel, true, guess, i)))['score'] for i in tid]) for th in cand])
        rk = np.empty(pop); rk[np.argsort(Fs)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
        g = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma); mom = b1 * mom + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        theta = theta + lr * (mom / (1 - b1 ** (gen + 1))) / (np.sqrt(v / (1 - b2 ** (gen + 1))) + 1e-8)
        np.savez(ck[:-4] + '_tmp.npz', theta=theta, mom=mom, v=v, gen=gen + 1, hist=np.array(hist, dtype=object), rng=np.array(rng.bit_generator.state, dtype=object)); os.replace(ck[:-4] + '_tmp.npz', ck)
    np.savez(f'{HERE}/runs/{name}.npz', theta=theta); te = range(NTRAIN, NTRAIN + NTEST); out = dict(test=test_cell(theta, feel, true, guess, te))
    if feel != 'none':   # the same cell with its feel input taken away / with the other source of feel
        out['test_feel_off'] = test_cell(theta, 'none', true, guess, te); out['test_with_' + ('true' if feel == 'guess' else 'guess')] = test_cell(theta, 'true' if feel == 'guess' else 'guess', true, guess, te)
    out['start_reach_cell'] = test_cell(pad(np.load(f'{HERE}/runs/tskill_reach_{seed}_musc_eye_radial_scratch_m24.npz')['theta']), feel, true, guess, te)
    json.dump(dict(config=cfg, history=hist, **out, seconds=round(time.time() - t0)), open(f'{OUT}/{name}.json', 'w'), indent=1); print('---', name, json.dumps(out), flush=True)


def obj_outline(p, c, R):
    """the object's outline in the x-z plane at centre c with rotation R (2 x 2, from xmat)"""
    sz, sh, a = p['size'], p['shape'], np.linspace(0, 2 * np.pi, 60)
    if sh == 0: Q = sz * np.stack([np.cos(a), np.sin(a)], 1)
    elif sh == 1: Q = sz * np.array([[1, 1], [-1, 1], [-1, -1], [1, -1], [1, 1]], float); r = p['rot']; Q = Q @ np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]])
    else:
        r = 0.5 * sz; h = np.linspace(-np.pi / 2, np.pi / 2, 30); Q = np.concatenate([np.stack([sz + r * np.cos(h), r * np.sin(h)], 1), np.stack([-sz - r * np.cos(h), -r * np.sin(h)], 1)])
        Q = Q @ np.array([[np.cos(p['rot']), -np.sin(p['rot'])], [np.sin(p['rot']), np.cos(p['rot'])]])
    if sh == 1: Q = Q @ np.array([[1, 0], [0, -1]])   # the box's own rotation is in the geom (z up), the rest from R
    if sh == 2: Q = Q @ np.array([[1, 0], [0, -1]])
    return c + Q @ R.T if sh else c + Q


# ---------------------------------------------------------------- live learning: try, feel whether it held, try the next hypothesis
def hypotheses(gseed, idx):
    """the touch school's ranked guesses (segment, side) for each touch: P(segment) from its 'centred on me' softmax times P(side) from
    that segment's side readout; top 3"""
    import torch; b = np.load(f'{HERE}/runs/feel_bank{SUF}.npz'); net = tc.Brain(); net.load_state_dict(torch.load(f'{HERE}/runs/ttouch2{SUF}_shared_{gseed}.pt')); net.eval()
    with torch.no_grad(): w, att, what, img = net(torch.from_numpy(b['skin'][list(idx)]))
    ps = att.numpy(); pside = torch.sigmoid(w[..., 2]).numpy(); out = []
    for i in range(len(ps)):
        c = [(ps[i, k] * (pside[i, k] if sd > 0 else 1 - pside[i, k]), k, sd) for k in range(N) for sd in (1, -1)]; c.sort(reverse=True); out.append([(k, sd) for _, k, sd in c[:3]])
    return out


def live(tries=3):
    """up to `tries` attempts on the same object (the hand presents it again at the same spot). After a drop the failed hypothesis is
    crossed out and the next most likely one is tried. guess: the touch school's ranking; none: contact segment with a coin side, then
    the other side, then the segment below; true: the true touch every time (the rule is deterministic, so retries cannot help)."""
    res = {}; te = list(range(NTRAIN, NTRAIN + NTEST))
    for gs in (1, 2, 3):
        true, guess = load_bank(gs); H_ = hypotheses(gs, te)
        for arm in (('guess', 'none') if gs == 1 else ('guess',)):
            got = np.zeros((len(te), tries), bool); gotc = np.zeros((len(te), tries), bool)
            for j, i in enumerate(te):
                if arm == 'guess': cands = [dict(guess[i], seg=k, side=sd) for k, sd in H_[j]]
                else:
                    W = FeelWorld(true[i]); I0 = none_info(W); cands = [I0, dict(I0, side=-I0['side']), dict(I0, seg=min(I0['seg'] + 1, N - 2))]
                for a in range(tries):
                    r = episode(true[i], Rule(cands[a], **RULE)); got[j, a], gotc[j, a] = r['held'], r['caught']
                    if r['held']: break
            key = f'{arm}_school{gs}'; res[key] = dict(held_by_try=[float(got[:, :a + 1].any(1).mean()) for a in range(tries)], caught_by_try=[float(gotc[:, :a + 1].any(1).mean()) for a in range(tries)],
                                                       mean_tries_when_held=float(np.mean([np.argmax(g) + 1 for g in got if g.any()])))
            print(key, json.dumps(res[key]), flush=True)
    json.dump(res, open(f'{OUT}/feel_live{SUF}.json', 'w'), indent=1)


def _evalone(args):
    feel, seed = args; true, guess = load_bank(seed); te = range(NTRAIN, NTRAIN + NTEST); th = np.load(f'{HERE}/runs/tfeel_{feel}_{seed}{SUF}.npz')['theta']
    out = {'own': test_cell(th, feel, true, guess, te)}
    if feel != 'none': out['feel_off'] = test_cell(th, 'none', true, guess, te); other = 'true' if feel == 'guess' else 'guess'; out[f'with_{other}'] = test_cell(th, other, true, guess, te)
    return f'{feel}_{seed}', out


def evalcells():
    """every trained cell on the 300 test touches (held and caught): with its own feel input, with it taken away, with the other source"""
    from multiprocessing import Pool
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_evalone, [(f, s) for f in ('none', 'guess', 'true') for s in (1, 2, 3)]))
    for k, v in res.items(): print(k, {a: (round(b['held'], 3), round(b['caught'], 3)) for a, b in v.items()}, flush=True)
    json.dump(res, open(f'{OUT}/tfeel_eval{SUF}.json', 'w'), indent=1)


def anim(path, arms, items, gseed=1):
    """arms: list of (label, controller maker taking (true touch, guess) -> controller); items: test touch indices. One row per touch."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.animation import FuncAnimation, PillowWriter
    true, guess = load_bank(gseed); rows = []
    for i in items: rows.append([(lab, episode(true[i], mk(true[i], guess[i]), record=True), true[i]) for lab, mk in arms])
    nr, nc = len(rows), len(arms); fig, axs = plt.subplots(nr, nc, figsize=(2.3 * nc, 2.6 * nr)); axs = np.atleast_2d(axs); nt = len(rows[0][0][1]['trace']); na = int(TA / DTT)
    def draw(f):
        for r_, row in enumerate(rows):
            for c_, (lab, r, p) in enumerate(row):
                ax = axs[r_, c_]; ax.clear(); P, o, R = r['trace'][f]; ax.fill_between([-0.9, 0.9], tt.BASEZ + 0.06, tt.BASEZ + 0.15, color='0.3')
                Q = obj_outline(p, o, R); ax.fill(Q[:, 0], Q[:, 1], color=(0.3, 0.7, 0.3))
                for j in range(N): ax.plot(P[j:j + 2, 0], P[j:j + 2, 1], '-', color=(0.75, 0.35, 0.55), lw=1.5 + 8 * tt.radii(N)[j] / tt.R0, solid_capstyle='round')
                ax.set_xlim(-0.9, 0.9); ax.set_ylim(0.4, tt.BASEZ + 0.15); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
                ph = 'hand holds' if f < na else 'let go'; ax.set_title(f'{lab}\n{f * DTT:.1f} s {ph}' + (f'  {"HELD" if r["held"] else "dropped"}' if f >= nt - 1 - 10 else ''), fontsize=7)
    a = FuncAnimation(fig, draw, frames=list(range(0, nt, 2)) + [nt - 1] * 12); a.save(path, writer=PillowWriter(fps=20)); plt.close(fig); return path


if __name__ == '__main__' and len(sys.argv) > 1:
    if sys.argv[1] == 'bank': bank()
    elif sys.argv[1] == 'design': design()
    elif sys.argv[1] == 'rule': rule()
    elif sys.argv[1] == 'train': train()
    elif sys.argv[1] == 'eval': evalcells()
    elif sys.argv[1] == 'live': live()
