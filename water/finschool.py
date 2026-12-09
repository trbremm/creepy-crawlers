"""The FIN school: a mini school that stacks on the shelf (owner 12-08: "mini skill schools that compound").
A fin cell is a library cell on the standard port: [F(y, s), P, P], one field slice holding the arrow (wave y, steer s) that the shelf's
wave chain and cord chain give at its joint; the bend is FAMP * arrow x of slice 1. One copy per joint; an octopus arm reuses it as is.
Rule of 12-08: averaged links (divided by density) and a new density each batch (0.5-3x, jitter 0.05; library/density.py DenseStrip).

  STAGE=sup SEED=1 python water/finschool.py   teacher: x = 0.75 (y - 0.3 s), one tick late (the hand glue of fish.py, as a cell);
                                                 y a sine of period 12-28 ticks (amplitude 0.5-1), s a cord line; 2,000 steps
                                                 -> library/parts/fin_sup_s<seed>
  STAGE=es  SEED=1 python water/finschool.py   start from fin_sup_s<seed>, evolution strategies IN THE WATER: the fish of fish.py (shelf
                                                 clock, wave_body_avg_s2, relay_avg_s3) with fin cells at every joint follows a heading
                                                 course (target heading turns by up to +-90 deg every 2-4 s; the steer line is the clipped
                                                 heading error, standing in for the eye + steer parts); reward = metres per second swum
                                                 along the target heading. Density drawn per generation. -> library/parts/fin_es_s<seed>
Scores: course speed for hand glue / this fin at densities 0.5, 1, 2, 3 (3 courses each)."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library')
for p in (HERE, LIB, os.path.join(HERE, '..', 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
import port as PT, lib, density as DN, compose as CP
import water as W
DN.KEEP_HEAR = False
torch.set_num_threads(1)
STAGE, SEED = os.environ.get('STAGE', 'sup'), int(os.environ.get('SEED', '1'))
FIELD = int(os.environ.get('FIELD', '0'))          # FIELD=1: the fin as a field part (library/fieldpart.py; log 2026-12-09 13:45) -> fin_{sup,es}_field_s<seed>
TAGF = '_field' if FIELD else ''
LAY, OUTS, FAMP, GTEACH = ['F', 'P', 'P'], [1], 0.4 / 0.75, 0.3
MS = [0.5, 0.75, 1.0, 2.0, 3.0]
SHELF_FISH = dict(clock='wave_invert_s2', wave='wave_body_avg_s2', cord='relay_avg_s3')
os.makedirs(f'{HERE}/results', exist_ok=True)


class Part(torch.nn.Module):                                   # as library/school.py Part
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); K = PT.K; u = torch.rand(K, 3, generator=g); s = 0.5
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95); self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1]); z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        self.B = torch.nn.Parameter(s * torch.randn(4, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, generator=g))
        self.A = torch.nn.Parameter(s * torch.randn((), generator=g)); self.base = torch.nn.Parameter(0.1 * torch.randn(K, generator=g))

    def part(self, detach=False):
        f = (lambda t: t.detach().clone()) if detach else (lambda t: t)
        return dict(r=f(torch.sigmoid(self.r_raw)), th=f(self.th), z=f(torch.sigmoid(self.z_raw)), B=f(self.B), G=f(self.G), A=f(self.A), base=f(self.base))

    def load_part(self, p):
        with torch.no_grad():
            self.r_raw.copy_(torch.logit(p['r'].clamp(1e-4, 1 - 1e-4))); self.th.copy_(p['th']); self.z_raw.copy_(torch.logit(p['z'].clamp(1e-4, 1 - 1e-4)))
            self.B.copy_(p['B']); self.G.copy_(p['G']); self.A.copy_(p['A']); self.base.copy_(p['base'])


def strip(slots, m, rng):
    import fieldpart as FPT
    if any(isinstance(x, FPT.FieldPart) for x in slots): return FPT.CloudStrip(slots, m, rng)   # field part (library/fieldpart.py): sampled afresh at any density
    return PT.Strip(slots) if m == 1 else DN.DenseStrip(slots, m, True, rng)


def get(name):
    """a shelf part by name: field parts (meta field=True) as fieldpart.FieldPart, others as part dicts"""
    if name.endswith('@1x'):                                                   # a field part baked at 1x (fieldpart.bake): what the browser toy runs
        import fieldpart as FPT; return FPT.bake(FPT.load(name[:-3]))
    if lib.meta(name).get('field'):
        import fieldpart as FPT; return FPT.load(name)
    return lib.load(name)


def teacher(y, s): return 0.75 * (y - GTEACH * s)


def seq(B, T, rng):
    from cord import line
    t = torch.arange(T)[None].float(); P = torch.tensor(rng.uniform(12, 28, (B, 1)), dtype=torch.float32)
    ph = torch.tensor(rng.uniform(0, 2 * np.pi, (B, 1)), dtype=torch.float32); a = torch.tensor(rng.uniform(0.5, 1.0, (B, 1)), dtype=torch.float32)
    y = a * torch.sin(2 * np.pi * t / P + ph); s = line(B, T, rng); return y, s


def cell_out(p, y, s, m, rng, noise=0.0):
    st = strip([None if c == 'F' else p for c in LAY], m, rng); h = st.zeros(y.shape[0]); out = []
    for t in range(y.shape[1]): h, ar = st.step(h, torch.stack([y[:, t], s[:, t]], -1)[:, None], noise); out.append(ar[:, OUTS[0], 0])
    return torch.stack(out, 1)


def sup_score(p, m, draws=2):
    r = []
    for d in range(draws if m != 1 else 1):
        y, s = seq(256, 300, np.random.default_rng(999)); out = cell_out(p, y, s, m, np.random.default_rng(100 * d + int(10 * m)))
        yl = teacher(y, s); yl = torch.cat([yl[:, :1], yl[:, :-1]], 1); r.append(float(torch.sqrt(((out[:, 10:] - yl[:, 10:]) ** 2).mean())))
    return float(np.mean(r))


def new_net():
    if FIELD:
        import fieldpart as FPT; return FPT.FieldPart(SEED)
    return Part(SEED)


def save(name, p, meta):
    if FIELD:
        import fieldpart as FPT; meta = dict(meta, field=True); FPT.save(name, p, meta); return
    lib.save(name, p, meta)


def school_sup(steps=int(os.environ.get('STEPS', '2000'))):
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 31); net = new_net(); opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, steps + 1):
        y, s = seq(64, 100, rng); tg = teacher(y, s); tg = torch.cat([tg[:, :1], tg[:, :-1]], 1); m = float(rng.choice(MS))
        out = cell_out(net.part(), y, s, m, rng, PT.NOISE); loss = ((out[:, 3:] - tg[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'fin sup s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad(): sc = {f'rmse_m{m}': round(sup_score(p, m), 4) for m in (0.5, 1.0, 2.0, 3.0)}
    print(f'fin_sup{TAGF}_s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='fin', seed=SEED, port=dict(slots=LAY, out_slices=OUTS, fields=['(wave y, steer s) at the joint'], outputs=[f'bend / {FAMP:.3f} rad']),
                school=dict(script='water/finschool.py', env=dict(STAGE='sup', SEED=SEED), steps=steps, teacher='x = 0.75 (y - 0.3 s), one tick late; y sine 12-28 ticks, s cord line'),
                rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05', scores=sc,
                ready=all(v <= 0.10 for k, v in sc.items() if k != 'rmse_m0.5'), bar='RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density', minutes=round((time.time() - t0) / 60, 1))
    save(f'fin_sup{TAGF}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/fin_sup{TAGF}_s{SEED}.json', 'w'), indent=1)


# ------------------------------------------------------------------------- the water course (shared with the tests)
class FinMuscles:
    """fin cells at every joint (one strip, B = joints), optionally at density m; or 'hand' glue"""
    def __init__(self, p, n, m=1.0, rng=None, flip=None):
        self.hand = p == 'hand'; self.flip = np.ones(n) if flip is None else np.asarray(flip, float)
        self.mirror = int(os.environ.get('FINMIRROR', '0'))   # FINMIRROR=1: mirror pair (an operation, no training): each joint also runs the cell on
        # (-y, -s) and bends by half the difference, so the bend is odd in (y, s) and any learned offset cancels (log 2026-12-09 field fin)
        if not self.hand: self.st = strip([None if c == 'F' else p for c in LAY], m, rng or np.random.default_rng(0)); self.h = self.st.zeros(n * (2 if self.mirror else 1))

    @torch.no_grad()
    def step(self, y, s):
        y, s = np.asarray(y) * self.flip, np.asarray(s) * self.flip
        if self.hand: b = 0.4 * y - 0.12 * s
        else:
            f = np.stack([y, s], 1)
            if self.mirror: f = np.concatenate([f, -f], 0)
            self.h, ar = self.st.step(self.h, torch.tensor(f[:, None], dtype=torch.float32)); x = ar[:, OUTS[0], 0].numpy()
            b = FAMP * ((x[:len(y)] - x[len(y):]) / 2 if self.mirror else x)
        return b * self.flip


class ShelfDrive:
    """clock ring -> wave chain -> y per joint; steer s0 -> cord chain -> s per joint (shelf parts; wave and cord at density m)"""
    def __init__(self, n, m=1.0, rng=None, parts=SHELF_FISH):
        rng = rng or np.random.default_rng(0)
        self.clock = CP.Ring(get(parts['clock']), 7)
        self.wave = DChain(get(parts['wave']), n, m, rng); self.cord = DChain(get(parts['cord']), n, m, rng); self.c_prev = torch.zeros(1, 2); self.s_prev = torch.zeros(1, 2)

    @torch.no_grad()
    def step(self, s0):
        s = self.cord.step(self.s_prev)[0].numpy(); self.s_prev = torch.tensor([[s0, 0.0]])
        c = self.clock.step(); y = self.wave.step(self.c_prev)[0].numpy(); self.c_prev = torch.stack([c, torch.zeros_like(c)], 1); return y, s


class DChain:
    """compose.Chain with one piece, at density m"""
    def __init__(self, p, n, m, rng): self.st = strip([None] + [p] * n, m, rng); self.h = self.st.zeros(1)

    def step(self, head): self.h, ar = self.st.step(self.h, head[:, None]); return ar[:, 1:, 0]


def course(muscle, seed, m=1.0, T=600, nj=8, flip_seed=None, body=None, drive=None):
    """heading course: returns metres per second along the target heading"""
    rng = np.random.default_rng(seed); b = body or W.fish(nj); b.reset(th=0.0); tgt = 0.0; nxt = int(rng.integers(100, 200)); gain = 0.0
    dr = drive or ShelfDrive(nj, m, np.random.default_rng(seed + 5)); mus = muscle if isinstance(muscle, FinMuscles) else FinMuscles(muscle, nj, m, np.random.default_rng(seed + 7))
    for t in range(T):
        if t == nxt: tgt += rng.uniform(-np.pi / 2, np.pi / 2); nxt += int(rng.integers(100, 200))
        err = np.remainder(tgt - b.th + np.pi, 2 * np.pi) - np.pi; s0 = float(np.clip(2 * err / np.pi, -1, 1))
        y, s = dr.step(s0); v, _ = b.step([mus.step(y, s)])
        if t >= 50: gain += v[0] * np.cos(tgt) + v[1] * np.sin(tgt)
    return gain / (T - 50)


def school_es(gens=int(os.environ.get("GENS", "100")), pop=int(os.environ.get("POP", "12")), sigma=float(os.environ.get("SIGMA", "0.005")), lr=float(os.environ.get("LR", "0.002"))):   # careful ES (SCHOOLS.md): sigma .005, lr .002
    if FIELD: p0 = get(f'fin_sup_field_s{SEED}'); net = new_net(); net.load_state_dict(p0.state_dict()); net.requires_grad_(False)
    else: p0 = lib.load(f'fin_sup_s{SEED}'); net = Part(SEED); net.load_part(p0)
    vec = torch.nn.utils.parameters_to_vector(net.parameters()).detach().clone()
    rng = np.random.default_rng(SEED + 500); opt_m = torch.zeros_like(vec); opt_v = torch.zeros_like(vec); hist = []; t0 = time.time(); best = (-1e9, vec.clone())
    def score(v, cs, m):
        torch.nn.utils.vector_to_parameters(v, net.parameters()); p = net.part(True); return np.mean([course(p, c, m, T=400) for c in cs])
    for g in range(1, gens + 1):
        cs = [int(rng.integers(1e6)) for _ in range(2)]; m = float(rng.choice(MS)); eps = torch.randn(pop, len(vec), generator=torch.Generator().manual_seed(int(rng.integers(1e9))))
        R = np.array([[score(vec + sigma * e, cs, m), score(vec - sigma * e, cs, m)] for e in eps])
        ranks = np.argsort(np.argsort(R.ravel())).reshape(R.shape) / (R.size - 1) - 0.5; w = torch.tensor(ranks[:, 0] - ranks[:, 1], dtype=torch.float32)
        grad = -(w[:, None] * eps).sum(0) / (pop * sigma)
        opt_m = 0.9 * opt_m + 0.1 * grad; opt_v = 0.999 * opt_v + 0.001 * grad ** 2; vec = vec - lr * (opt_m / (1 - 0.9 ** g)) / (torch.sqrt(opt_v / (1 - 0.999 ** g)) + 1e-8)
        if g % 10 == 0 or g == 1:
            cur = score(vec, [11, 12, 13], 1.0); hist.append(dict(gen=g, pop_mean=round(float(R.mean()), 3), center_1x=round(float(cur), 3)))
            print(f'fin es s{SEED} gen {g} m {m} pop {R.mean():.3f} centre@1x {cur:.3f} {time.time() - t0:.0f}s', flush=True)
            if cur > best[0]: best = (cur, vec.clone())
    torch.nn.utils.vector_to_parameters(best[1], net.parameters()); p = net.part(True)
    sc = fin_tests(p); sc_sup = fin_tests(p0); sc_hand = fin_tests('hand')
    meta = dict(kind='cell', job='fin', seed=SEED, port=dict(slots=LAY, out_slices=OUTS, fields=['(wave y, steer s) at the joint'], outputs=[f'bend / {FAMP:.3f} rad']),
                school=dict(script='water/finschool.py', env=dict(STAGE='es', SEED=SEED, FIELD=FIELD), gens=gens, pop=pop, sigma=sigma, start=f'fin_sup{TAGF}_s{SEED}',
                            reward='m/s along a turning target heading, fish of shelf clock/wave/cord + fins, density drawn per generation'),
                rule='averaged links (divided by density), density 0.5-3x per generation', scores=dict(es=sc, sup=sc_sup, hand=sc_hand),
                ready=all(sc[k] >= sc_hand[k] * 0.9 for k in ('m1.0', 'm2.0', 'm3.0')), bar='course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)',
                minutes=round((time.time() - t0) / 60, 1))
    print(f'fin_es{TAGF}_s{SEED}: es {sc} sup {sc_sup} hand {sc_hand}', flush=True)
    save(f'fin_es{TAGF}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/fin_es{TAGF}_s{SEED}.json', 'w'), indent=1)


def fin_tests(p, courses=(901, 902, 903)):
    return {f'm{m}': round(float(np.mean([course(p, c, m) for c in courses])), 3) for m in (0.5, 1.0, 2.0, 3.0)}


if __name__ == '__main__':
    if STAGE == 'sup': school_sup()
    elif STAGE == 'es': school_es()
    elif STAGE == 'test':
        out = {n: fin_tests(n if n == 'hand' else get(n)) for n in os.environ.get('PARTS', 'hand').split(',')}; print(json.dumps(out, indent=1))
        if os.environ.get('SAVE'): p = f'{HERE}/results/fin_course_tests.json'; old = json.load(open(p)) if os.path.exists(p) else {}; old.update(out); json.dump(old, open(p, 'w'), indent=1)
