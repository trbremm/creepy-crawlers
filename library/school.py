"""Schools of the part library (LOG 2026-12-08 10:34). Every part is trained once, only against the standard port (library/port.py):
its inputs arrive in field slices, its outputs are arrows of its own slices. No trained read-out, no input gains. Results go on the shelf.
  JOB=relay SEED=1 python library/school.py    chain: pass the slow steer line on (bug/cord.py line), 12 slices, 0-3 field joins per batch
  JOB=seek  SEED=1 python library/school.py    cell [F(left eye, right eye), P, P], steer = arrow x of slice 1 (teacher bug/seek.py, dark stretches)
  JOB=leg   SEED=1 python library/school.py    cell [F(wave, steer), P, P, F(angle, lift)], swing = x of slice 1, lift = x of slice 2;
                                               reflex teacher of bug/handcheck.py, DAgger on the 4-segment millipede (as bug/leg.py)
  JOB=antenna SEED=1 python library/school.py  cell [F(steer, 0), P, F(left feeler, right feeler)], steer = x of slice 1
Writes library/parts/<job>_s<seed>.{pt,json} and library/results/school_<job>_s<seed>.json."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib
for p in (os.path.join(HERE, '..', 'bug'), os.path.join(HERE, '..', 'walk')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
JOB, SEED = os.environ.get('JOB', 'relay'), int(os.environ.get('SEED', '1'))
K = PT.K
LAYOUT = dict(nangle=(['F', 'P', 'P'], [1]), angle=(['F', 'P', 'P'], [1]), mult=(['F', 'P', 'F'], [1]), seek=(['F', 'P', 'P'], [1]), leg=(['F', 'P', 'P', 'F'], [1, 2]), antenna=(['F', 'P', 'F'], [1]))
VER = os.environ.get('VER', '')                       # v2 (LOG 2026-12-08): seek and antenna cells with more slices, 4,000 steps
LATE = 1 if (VER == '_v3' or JOB in ('mult', 'angle', 'nangle')) else 0                      # v3: the teacher one tick late is the target (the port lag; LOG 2026-12-08)
def late(y): return torch.cat([y[:, :LATE], y[:, :y.shape[1] - LATE]], 1) if LATE else y
if VER == '_v2': LAYOUT.update(seek=(['P', 'F', 'P', 'P'], [2]), antenna=(['P', 'F', 'P', 'F', 'P'], [2]))
os.makedirs(f'{HERE}/results', exist_ok=True)

# AVG=1 (owner 12-08, "averaging should be a rule"; LOG 2026-12-08 14:52, 15:09): every training batch runs the part at a new point density
# (m copies per point, m in MS_AVG, copies jittered 0.05; m < 1 keeps a random share) with links divided by m (a mean over neighbours).
# Only while schooling (the part's tensors carry gradients); rollouts and tests use the plain port.Strip, which at m = 1 IS the averaged rule.
# Saved as <job><ver>_avg_s<seed>.
AVG = int(os.environ.get('AVG', '0')); MS_AVG = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
if AVG:
    import density as DN
    DN.KEEP_HEAR = False; _PlainStrip = PT.Strip; _arng = np.random.default_rng(SEED + 77)
    def _avg_strip(slots, loop=False):
        p = next(x for x in slots if x is not None)
        if p['r'].requires_grad: return DN.DenseStrip(slots, float(_arng.choice(MS_AVG)), True, _arng)
        return _PlainStrip(slots, loop)
    PT.Strip = _avg_strip

# FIELD=1 (log 2026-12-09, "Crack the low-density scaling problem"): the part is a library/fieldpart.FieldPart (place and drive smooth
# functions of angle, sampled afresh by every strip) and every strip is a fieldpart.CloudStrip (field slices at even angles, links averaged,
# jitter 0.05). While schooling each strip draws its density from MS_AVG; frozen parts run at m = 1 (jittered). Saved as <job><ver>_field_s<seed>.
FIELD = int(os.environ.get('FIELD', '0')); ARC = int(os.environ.get('ARC', '0'))
if ARC: os.environ.setdefault('Q', 'auto')
if FIELD:
    import fieldpart as FP
    _frng = np.random.default_rng(SEED + 77)
    def _field_strip(slots, loop=False):
        p = next(x for x in slots if x is not None)
        train = isinstance(p, FP.FieldPart) and p.A.requires_grad
        m = float(_frng.choice(MS_AVG)) if train else 1.0
        if ARC:                                   # ARC=1 (log 2026-12-13, owner chose "explore it as a school"): arc links, each point stands for its arc
            import legwhy; return legwhy.GroupStrip(slots, m, _frng, loop=loop)
        return FP.CloudStrip(slots, m, _frng, loop=loop)
    PT.Strip = _field_strip


class Part(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); u = torch.rand(K, 3, generator=g); s = 0.5
        r = torch.sqrt(u[:, 0]).clamp(0.05, 0.95); self.r_raw = torch.nn.Parameter(torch.log(r / (1 - r)))
        self.th = torch.nn.Parameter(2 * math.pi * u[:, 1]); z = u[:, 2].clamp(0.02, 0.98); self.z_raw = torch.nn.Parameter(torch.log(z / (1 - z)))
        self.B = torch.nn.Parameter(s * torch.randn(4, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, generator=g))
        self.A = torch.nn.Parameter(s * torch.randn((), generator=g)); self.base = torch.nn.Parameter(0.1 * torch.randn(K, generator=g))

    def part(self, detach=False):
        f = (lambda t: t.detach().clone()) if detach else (lambda t: t)
        return dict(r=f(torch.sigmoid(self.r_raw)), th=f(self.th), z=f(torch.sigmoid(self.z_raw)), B=f(self.B), G=f(self.G), A=f(self.A), base=f(self.base))


def cell_run(p, lay, outs, fields, noise=0.0):
    """fields [B, T, nfield, 2] -> outputs [B, T, len(outs)]"""
    st = PT.Strip([None if s == 'F' else p for s in lay]); h = st.zeros(fields.shape[0]); out = []
    for t in range(fields.shape[1]):
        h, ar = st.step(h, fields[:, t], noise); out.append(ar[:, outs, 0])
    return torch.stack(out, 1)


# ---------------------------------------------------------------- relay chain
WARM, TOL = 6, 0.25


def chain_run(p, kinds, x, noise=0.0):
    """kinds: 'F' or 'P' per slice (slice 0 = head field); x [B, T] the line written into the head. -> arrows x [B, T, S]"""
    st = PT.Strip([None if k == 'F' else p for k in kinds]); B, T = x.shape; h = st.zeros(B); prev = torch.zeros(B, len(kinds), 2); out = []
    joins = [i for i in st.fidx if i > 0]
    for t in range(T):
        f = torch.stack([torch.stack([x[:, t], torch.zeros(B)], 1)] + [prev[:, i - 1] for i in joins], 1)
        h, prev = st.step(h, f, noise); out.append(prev[..., 0])
    return torch.stack(out, 1)


def chain_design(x, kinds):
    B, T = x.shape; Y = torch.zeros(B, T, len(kinds)); start = []
    for i in range(len(kinds)):
        if i: Y[:, i:, i] = x[:, :T - i]
        start.append(i + WARM)
    return Y, (torch.arange(T)[:, None] >= torch.tensor(start)[None]).float()


def chain_kinds(pieces):
    k = ['F']
    for i, n in enumerate(pieces):
        if i: k.append('F')
        k += ['P'] * n
    return k


@torch.no_grad()
def relay_score(p, pieces, rng, B=64, parts=None):
    from cord import line
    kinds = chain_kinds(pieces); T = len(kinds) + WARM + 120; x = line(B, T, rng)
    if parts is None: out = chain_run(p, kinds, x)
    else: out = chain_run_mixed(parts, pieces, x)
    Y, m = chain_design(x, kinds); di = [i for i, k in enumerate(kinds) if k == 'P']
    rmse = torch.sqrt((((out - Y) ** 2) * m[None]).sum((0, 1)) / (m.sum(0) * B))[di]; ok = (rmse < TOL).float()
    return dict(followed=float(ok.mean()), tail=bool(ok[-1] > 0), rmse_tail=float(rmse[-1]), rmse_median=float(rmse.median()), n=len(di))


def chain_run_mixed(parts, pieces, x):
    slots = [None]
    for i, (p, n) in enumerate(zip(parts, pieces)):
        if i: slots.append(None)
        slots += [p] * n
    st = PT.Strip(slots); B, T = x.shape; h = st.zeros(B); prev = torch.zeros(B, len(slots), 2); out = []; joins = [i for i in st.fidx if i > 0]
    for t in range(T):
        f = torch.stack([torch.stack([x[:, t], torch.zeros(B)], 1)] + [prev[:, i - 1] for i in joins], 1); h, prev = st.step(h, f); out.append(prev[..., 0])
    return torch.stack(out, 1)


def school_relay(net, rng, steps):
    from cord import line
    opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time(); NSEG = 12
    for step in range(1, steps + 1):
        k = int(rng.integers(0, 4)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
        kinds = chain_kinds(np.diff([0] + cuts + [NSEG]).tolist()); T = len(kinds) + WARM + 60; x = line(32, T, rng)
        Y, m = chain_design(x, kinds); out = chain_run(net.part(), kinds, x, PT.NOISE); di = [i for i, kk in enumerate(kinds) if kk == 'P']
        loss = (((out - Y) ** 2) * m[None])[:, :, di].sum() / (m[:, di].sum() * 32)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'relay s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = {}
    for n in (12, 24, 96): sc[f'alone_{n}'] = relay_score(p, [n], np.random.default_rng(900 + n))
    for n in (24, 96): sc[f'joins_every4_{n}'] = relay_score(p, [4] * (n // 4), np.random.default_rng(950 + n))
    for k, v in sc.items(): print(f'relay s{SEED} {k}: {v}', flush=True)
    meta = dict(kind='chain', job='relay', seed=SEED, port=lib.CHAIN_PORT,
                school=dict(script='library/school.py', env=dict(JOB='relay', SEED=SEED), steps=steps, slices=12, signal='bug/cord.py line (steps and ramps held 8-60 ticks), 0-3 field joins per batch'),
                scores=sc, ready=sc['alone_12']['followed'] == 1.0, bar='all 12 training slices followed (RMSE < 0.25)')
    return p, hist, meta


# ---------------------------------------------------------------- seek cell
def school_seek(net, rng, steps):
    os.environ.setdefault('DARK', '0.5'); import seek as SK; SK.DARK = 0.5
    lay, outs = LAYOUT['seek']; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, steps + 1):
        x = SK.eyes_seq(64, 100, rng); y = late(SK.teacher(x[..., 0], x[..., 1])); out = cell_run(net.part(), lay, outs, x[:, :, None], PT.NOISE)[..., 0]
        loss = ((out[:, 5:] - y[:, 5:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'seek s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1]); out = cell_run(p, lay, outs, x[:, :, None])[..., 0]
        rmse = float(torch.sqrt(((out[:, 5:] - y[:, 5:]) ** 2).mean())); sign = float(((out[:, 5:] > 0) == (y[:, 5:] > 0)).float().mean())
        dark = float(cell_run(p, lay, outs, torch.zeros(1, 200, 1, 2))[0, -1, 0])
    sc = dict(rmse=rmse, sign=sign, dark=dark); print(f'seek s{SEED}: {sc} (teacher dark 0.3)', flush=True)
    meta = dict(kind='cell', job='seek', seed=SEED, port=dict(slots=lay, out_slices=outs, fields=['(left eye, right eye)'], outputs=['steer (s > 0 = turn left)']),
                school=dict(script='library/school.py', env=dict(JOB='seek', SEED=SEED), steps=steps, teacher='bug/seek.py teacher, eyes_seq with dark stretches (DARK 0.5)'),
                scores=sc, ready=rmse <= 0.10, bar='RMSE to the teacher <= 0.10 on 400-tick sequences')
    return p, hist, meta


# ---------------------------------------------------------------- antenna cell
def antenna_teacher(s, fl, fr):
    m = np.maximum(fl, fr) if isinstance(s, np.ndarray) else torch.maximum(fl, fr); mn = np.minimum(fl, fr) if isinstance(s, np.ndarray) else torch.minimum(fl, fr)
    v = (1 - m) * s + 2.0 * (fr - fl) + 1.5 * mn
    return np.clip(v, -1, 1) if isinstance(s, np.ndarray) else torch.clamp(v, -1, 1)


def antenna_seq(B, T, rng):
    from cord import line
    s = line(B, T, rng) * torch.tensor(rng.random((B, 1)) < 0.8, dtype=torch.float32)
    f = np.zeros((B, T, 2), np.float32)
    for b in range(B):                                     # touches: ramps up as a post comes near, held, then gone; sometimes both
        t = int(rng.integers(0, 30))
        while t < T:
            d = int(rng.integers(5, 40)); side = rng.choice([0, 1, 2]); peak = rng.uniform(0.3, 1.0)
            ramp = np.minimum(1.0, np.arange(d) / max(1, rng.integers(2, 12))) * peak
            if side < 2: f[b, t:t + d, side] = ramp[:max(0, min(d, T - t))]
            else: f[b, t:t + d, 0] = ramp[:max(0, min(d, T - t))]; f[b, t:t + d, 1] = (ramp * rng.uniform(0.3, 1.0))[:max(0, min(d, T - t))]
            t += d + int(rng.integers(5, 60))
    return s, torch.tensor(f)


def school_antenna(net, rng, steps):
    lay, outs = LAYOUT['antenna']; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    def fields(s, f): return torch.stack([torch.stack([s, torch.zeros_like(s)], -1), f], 2)
    for step in range(1, steps + 1):
        s, f = antenna_seq(64, 100, rng); y = late(antenna_teacher(s, f[..., 0], f[..., 1])); out = cell_run(net.part(), lay, outs, fields(s, f), PT.NOISE)[..., 0]
        loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'antenna s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        s, f = antenna_seq(256, 400, np.random.default_rng(999)); y = antenna_teacher(s, f[..., 0], f[..., 1]); out = cell_run(p, lay, outs, fields(s, f))[..., 0]
        rmse = float(torch.sqrt(((out[:, 3:] - y[:, 3:]) ** 2).mean())); sign = float(((out[:, 3:] > 0) == (y[:, 3:] > 0)).float().mean())
    sc = dict(rmse=rmse, sign=sign); print(f'antenna s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='antenna', seed=SEED, port=dict(slots=lay, out_slices=outs, fields=['(steer in, 0)', '(left feeler, right feeler)'], outputs=['steer out']),
                school=dict(script='library/school.py', env=dict(JOB='antenna', SEED=SEED), steps=steps,
                            teacher='s_out = clip((1 - max(fl, fr)) s + 2 (fr - fl) + 1.5 min(fl, fr)): turn away from the touched side, left when both touch'),
                scores=sc, ready=rmse <= 0.10, bar='RMSE to the teacher <= 0.10 on 400-tick sequences')
    return p, hist, meta


# ---------------------------------------------------------------- multiplier cell (owner 12-08: "A multiplication volume?")
def mult_seq(B, T, rng):
    """a: half the rows a slow line (cord.line), half a sine of period 12-28 ticks with a slowly varying amplitude (like a leg's swing);
    b: a slow line (like a gain set by the steer). Both in [-1, 1]."""
    from cord import line
    a = line(B, T, rng); b = line(B, T, rng); t = torch.arange(T)[None].float()
    P = torch.tensor(rng.uniform(12, 28, (B, 1)), dtype=torch.float32); ph = torch.tensor(rng.uniform(0, 2 * np.pi, (B, 1)), dtype=torch.float32)
    sine = torch.sin(2 * np.pi * t / P + ph) * (0.5 + 0.5 * line(B, T, rng).abs())
    a = torch.where(torch.tensor(rng.random((B, 1)) < 0.5), sine, a); return a, b


def school_mult(net, rng, steps):
    lay, outs = LAYOUT['mult']; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    def fields(a, b): z = torch.zeros_like(a); return torch.stack([torch.stack([a, z], -1), torch.stack([b, z], -1)], 2)
    for step in range(1, steps + 1):
        a, b = mult_seq(64, 100, rng); y = late(a * b); out = cell_run(net.part(), lay, outs, fields(a, b), PT.NOISE)[..., 0]
        loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'mult s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        a, b = mult_seq(256, 400, np.random.default_rng(999)); out = cell_run(p, lay, outs, fields(a, b))[..., 0]; y = a * b
        r = {l: float(torch.sqrt(((out[:, 10:] - y[:, 10 - l:400 - l]) ** 2).mean())) for l in (0, 1, 2)}
        sat = float(torch.sqrt(((out[:, 10:] - y[:, 9:399]) ** 2)[(a[:, 9:399].abs() > 0.8) & (b[:, 9:399].abs() > 0.8)].mean()))
    sc = dict(rmse_late1=r[1], rmse_ontime=r[0], rmse_late2=r[2], rmse_late1_both_large=sat); print(f'mult s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='mult', seed=SEED, port=dict(slots=lay, out_slices=outs, fields=['(a, 0)', '(b, 0)'], outputs=['a x b']),
                school=dict(script='library/school.py', env=dict(JOB='mult', SEED=SEED), steps=steps, teacher='a b, one tick late; a a slow line or a sine of period 12-28, b a slow line'),
                scores=sc, ready=r[1] <= 0.10, bar='RMSE <= 0.10 against a b one tick late, 400-tick sequences')
    return p, hist, meta


# ---------------------------------------------------------------- angle cell: a gain written as a turn (for the twist join)
def gain(s): return 1 - 1.5 * np.clip(s, 0, None) if isinstance(s, np.ndarray) else 1 - 1.5 * torch.clamp(s, min=0)


def school_angle(net, rng, steps):
    """[F(s, 0), P, P]; output = the WHOLE arrow of slice 1 (rot code), target the unit arrow at angle arccos(g), g = 1 - 1.5 max(0, s),
    one tick late. Fed through a twist join, (a, 0) becomes (a g, ...): the leg's stroke scaled by the teacher's amplitude rule."""
    from cord import line
    lay = LAYOUT['angle'][0]; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    def target(s): ph = torch.arccos(gain(s).clamp(-1, 1)); return late(torch.stack([torch.cos(ph), torch.sin(ph)], -1))
    def run(p, s, noise=0.0):
        st = PT.Strip([None if c == 'F' else p for c in lay]); h = st.zeros(s.shape[0]); out = []
        for t in range(s.shape[1]): h, ar = st.step(h, torch.stack([s[:, t], torch.zeros_like(s[:, t])], -1)[:, None], noise); out.append(ar[:, 1])
        return torch.stack(out, 1)
    for step in range(1, steps + 1):
        s = line(64, 100, rng); y = target(s); out = run(net.part(), s, PT.NOISE); loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'angle s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        s = line(256, 400, np.random.default_rng(999)); out = run(p, s); y = target(s)
        gerr = float(torch.sqrt(((torch.cos(torch.atan2(out[..., 1], out[..., 0])) - y[..., 0]) ** 2)[:, 10:].mean()))   # error of the gain the twist makes
        rmse = float(torch.sqrt(((out[:, 10:] - y[:, 10:]) ** 2).mean()))
    sc = dict(gain_rmse=gerr, arrow_rmse=rmse); print(f'angle s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='angle', seed=SEED, port=dict(slots=lay, out_slices=[1], out_code='rot (whole arrow)', fields=['(steer, 0); right legs through a half turn'], outputs=['unit arrow at angle arccos(g)']),
                school=dict(script='library/school.py', env=dict(JOB='angle', SEED=SEED), steps=steps, teacher='g = 1 - 1.5 max(0, s), arrow (cos, sin) of arccos g, one tick late'),
                scores=sc, ready=gerr <= 0.10, bar='the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences')
    return p, hist, meta


# ---------------------------------------------------------------- number-to-angle: the general multiplier with the twist join
def nangle_seq(B, T, rng):
    from cord import line
    b = line(B, T, rng); t = torch.arange(T)[None].float(); P = torch.tensor(rng.uniform(12, 28, (B, 1)), dtype=torch.float32)
    sine = torch.sin(2 * np.pi * t / P + torch.tensor(rng.uniform(0, 2 * np.pi, (B, 1)), dtype=torch.float32)) * (0.5 + 0.5 * line(B, T, rng).abs())
    return torch.where(torch.tensor(rng.random((B, 1)) < 0.5), sine, b).clamp(-1, 1)


def nangle_run(p, b, lay=None, noise=0.0):
    """b [B, T] -> the whole arrow of slice 1 [B, T, 2]"""
    lay = lay or LAYOUT['nangle'][0]; st = PT.Strip([None if c == 'F' else p for c in lay]); h = st.zeros(b.shape[0]); out = []
    for t in range(b.shape[1]): h, ar = st.step(h, torch.stack([b[:, t], torch.zeros_like(b[:, t])], -1)[:, None], noise); out.append(ar[:, 1])
    return torch.stack(out, 1)


def school_nangle(net, rng, steps):
    """[F(b, 0), P, P]; output the whole arrow of slice 1, target the unit arrow (b, sqrt(1 - b^2)), one tick late. Through a twist join,
    (a, 0) turned by this arrow gives x = a b: a general multiplier (owner 12-08: 'General multiplier')."""
    lay = LAYOUT['nangle'][0]; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    def target(b): return late(torch.stack([b, torch.sqrt((1 - b * b).clamp(min=0))], -1))
    for step in range(1, steps + 1):
        b = nangle_seq(64, 100, rng); y = target(b); out = nangle_run(net.part(), b, lay, PT.NOISE); loss = ((out[:, 3:] - y[:, 3:]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'nangle s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    with torch.no_grad():
        b = nangle_seq(256, 400, np.random.default_rng(999)); out = nangle_run(p, b, lay); y = target(b)
        c = torch.cos(torch.atan2(out[..., 1], out[..., 0])); gerr = float(torch.sqrt(((c - y[..., 0]) ** 2)[:, 10:].mean()))
    sc = dict(cos_rmse=gerr); print(f'nangle s{SEED}: {sc}', flush=True)
    meta = dict(kind='cell', job='nangle', seed=SEED, port=dict(slots=lay, out_slices=[1], out_code='rot (whole arrow)', fields=['(b, 0)'], outputs=['unit arrow at angle arccos b: a twist control']),
                school=dict(script='library/school.py', env=dict(JOB='nangle', SEED=SEED), steps=steps, teacher='(b, sqrt(1 - b^2)) one tick late; b a slow line or a sine of period 12-28'),
                scores=sc, ready=gerr <= 0.05, bar='cos of the output angle within RMSE 0.05 of b, 400-tick sequences')
    return p, hist, meta


# ---------------------------------------------------------------- leg cell (DAgger in the millipede)
def leg_fields(y, s, a, h, side):
    """per leg [n, 2 fields, 2]: (wave, steer) through a half turn on the right side; (angle / AMAX, 2 lift - 1)"""
    import crawl as C
    return np.stack([np.stack([y * side, s * side], 1), np.stack([a / C.AMAX, 2 * h - 1], 1)], 1)


def leg_rollout(p, ns, P, ph, sline, steps, rng, beta, record=True, noise=0.05, roll_m=None):
    import milli as M
    from handcheck import teacher
    lay, outs = LAYOUT['leg']; e = M.Millipede(ns); e.reset(int(rng.integers(1 << 30))); side, sg = e.side, e.sg; X, Y = [], []
    slots = [None if s == 'F' else p for s in lay]
    if p is not None and roll_m is not None:                 # LEG_MIXROLL: the frozen leg drives the body at another point density
        import fieldpart as FP; st = FP.CloudStrip(slots, roll_m, rng)
    else: st = PT.Strip(slots) if p is not None else None
    hh = st.zeros(e.n) if st else None
    for t in range(steps):
        y = np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P + ph) for i in range(ns)]) + noise * rng.standard_normal(ns); s = np.full(ns, sline[t])
        f = leg_fields(y[sg], s[sg], e.a, e.h, side); sw, lf = teacher(y[sg], e.a, e.h, s[sg], side); tgt = np.stack([sw, lf], 1)
        if st is not None:
            with torch.no_grad(): hh, ar = st.step(hh, torch.tensor(f, dtype=torch.float32))
            mine = ar[:, outs, 0].numpy()
        act = mine if (st is not None and rng.random() >= beta) else tgt
        if record: X.append(f); Y.append(tgt)
        *_, info = e.step(act)
    return (np.array(X), np.array(Y)) if record else None, info


def leg_dataset(p, n, rng, beta, ns=4, steps=240):
    from cord import line
    Xs, Ys = [], []
    for _ in range(n):
        P = rng.uniform(12, 28); ph = rng.uniform(0, 2 * np.pi); sl = line(1, steps, rng)[0].numpy() * (rng.random() < 0.7)
        rm = float(rng.choice(MS_AVG)) if (LEG_MIXROLL and p is not None) else None
        (X, Y), _ = leg_rollout(p, ns, P, ph, sl, steps, rng, beta, roll_m=rm); Xs.append(X.transpose(1, 0, 2, 3)); Ys.append(Y.transpose(1, 0, 2))
    return torch.tensor(np.concatenate(Xs), dtype=torch.float32), torch.tensor(np.concatenate(Ys), dtype=torch.float32)


def leg_walk(p, ns, P=16.0, s=0.0, steps=500, seed=0, teach=False, m=None):
    rng = np.random.default_rng(seed); _, info = leg_rollout(None if teach else p, ns, P, 0.0, np.full(steps, s), steps, rng, beta=0.0, record=False, roll_m=m)
    return dict(dist=float(np.hypot(info['x'], info['y'])), heading=float(info['heading']), belly=float(info['belly']))


LEG_MIXROLL = int(os.environ.get('LEG_MIXROLL', '0'))   # 1 (log 2026-12-13): DAgger rollouts with the frozen field leg at a density drawn from MS; LEG_BEST then
                                                     # keeps the round with the best mean walk over 0.5x, 1x, 2x (one jittered cloud each)
LEG_BEST = int(os.environ.get('LEG_BEST', '0'))   # 1 (log 2026-12-12 density director): keep the DAgger round whose part walked furthest straight (later rounds can unlearn)


def school_leg(net, rng, steps, rounds=int(os.environ.get('ROUNDS', '3')), crop=120):
    best = None; lay, outs = LAYOUT['leg']; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time(); data = leg_dataset(None, int(os.environ.get('LEG_N', '24')), rng, 1.0)   # LEG_N: teacher rollouts in round 0
    for r in range(rounds):
        X, Y = data; Tn = X.shape[1]
        for step in range(1, steps + 1):
            idx = torch.tensor(rng.integers(0, len(X), 64)); w0 = int(rng.integers(0, Tn - crop + 1))
            out = cell_run(net.part(), lay, outs, X[idx, w0:w0 + crop], PT.NOISE); loss = ((out[:, 10:] - Y[idx, w0 + 10:w0 + crop]) ** 2).mean()
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
            if step % 250 == 0 or step == 1: print(f'leg s{SEED} round {r} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        p = net.part(True); w = leg_walk(p, 4); tw = leg_walk(p, 4, teach=True); hist.append(dict(round=r, loss=round(loss.item(), 5), walk=w, teacher=tw))
        print(f'leg s{SEED} round {r}: walk {w} teacher {tw}', flush=True)
        sel = float(np.mean([leg_walk(p, 4, m=mm)['dist'] for mm in (0.5, 1.0, 2.0)])) if LEG_MIXROLL else w['dist']
        if LEG_MIXROLL: print(f'leg s{SEED} round {r}: mean walk over 0.5x/1x/2x {sel:.1f} m', flush=True)
        if LEG_BEST and (best is None or sel > best[0]): best = (sel, r, p)          # keep the round that walked furthest (school world, seed 0)
        if r < rounds - 1: new = leg_dataset(p, 24, rng, 0.0); data = tuple(torch.cat([a, b]) for a, b in zip(data, new))
    p = net.part(True) if not LEG_BEST else best[2]; sc = {}
    if LEG_BEST: print(f'leg s{SEED}: kept round {best[1]} (walk {best[0]:.1f} m)', flush=True)
    for ns in (3, 4, 8, 16):
        for P in (16, 22):
            for s in (-0.5, 0.0, 0.5):
                sc[f'ns{ns}_P{P}_s{s:+.1f}'] = dict(part=leg_walk(p, ns, P, s), teacher=leg_walk(p, ns, P, s, teach=True))
        k = f'ns{ns}_P16_s+0.0'; print(f"leg s{SEED} ns {ns}: straight part {sc[k]['part']['dist']:.1f} m teacher {sc[k]['teacher']['dist']:.1f} m; "
                                     f"s=+0.5 heading part {sc[f'ns{ns}_P16_s+0.5']['part']['heading']:.2f} teacher {sc[f'ns{ns}_P16_s+0.5']['teacher']['heading']:.2f}", flush=True)
    k = 'ns4_P16_s+0.0'; ratio = sc[k]['part']['dist'] / max(1e-6, sc[k]['teacher']['dist'])
    turn = min(abs(sc[f'ns4_P16_s{q}']['part']['heading']) / abs(sc[f'ns4_P16_s{q}']['teacher']['heading']) for q in ('+0.5', '-0.5'))
    meta = dict(kind='cell', job='leg', seed=SEED, kept_round=best[1] if LEG_BEST else None, port=dict(slots=lay, out_slices=outs, fields=['(wave, steer); right legs through a half turn', '(swing angle / AMAX, 2 lift - 1)'],
                outputs=['swing speed', 'lift speed']),
                school=dict(script='library/school.py', env=dict(JOB='leg', SEED=SEED), steps=steps, rounds=rounds, teacher='bug/handcheck.py reflex teacher; DAgger on 4 segments; wave period 12-28'),
                scores=dict(walk_ratio_ns4_P16=ratio, turn_ratio_ns4_P16=turn, **sc), ready=ratio >= 0.8 and turn >= 0.7,
                bar='walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)')
    return p, hist, meta



# ---------------------------------------------------------------- wave chain (the field-port wave of ribbon/fieldport.py, schooled here)
def school_wave(net, rng, steps):
    """JOB=wave_body | wave_invert: a chain [clock field] [part] x n with 0-3 port joins; every slice's arrow x must be the clock's sine
    delayed one tick per slice (wave_invert: sign flipped at every part slice), as fieldport.py CODE=dip. The clock is the head field (sin, 0)."""
    os.environ['CODE'] = 'dip'; sys.path.insert(0, PT.RIB); import fieldport as FP
    job = JOB.split('_')[1]; NSEG = 12; opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time()
    for step in range(1, steps + 1):
        k = int(rng.integers(0, 4)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
        pieces = np.diff([0] + cuts + [NSEG]).tolist(); kinds = chain_kinds(pieces)
        jobs = [None] + ['port' if kk == 'F' else job for kk in kinds[1:]]; T = len(kinds) + FP.WARM + 24
        P, ph, clock = FP.make_clock(32, T, rng); Y, start = FP.design(P, ph, jobs, T); m = FP.mask(start, T)
        out = chain_run(net.part(), kinds, clock[0], PT.NOISE); di = [i for i, kk in enumerate(kinds) if kk == 'P']
        loss = (((out - Y[..., 0]) ** 2) * m[None])[:, :, di].sum() / (m[:, di].sum() * 32)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1: hist.append(dict(step=step, loss=round(loss.item(), 5))); print(f'{JOB} s{SEED} step {step} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = {k: wave_score(p, job, *v) for k, v in WAVE_TESTS.items()}
    for k, v in sc.items(): print(f'{JOB} s{SEED} {k}: {v}', flush=True)
    meta = dict(kind='chain', job=job, seed=SEED, port=lib.CHAIN_PORT,
                school=dict(script='library/school.py', env=dict(JOB=JOB, SEED=SEED, AVG=AVG), steps=steps, slices=NSEG, signal='sine, period 12-24 ticks, 0-3 field slices at random joins'),
                scores=sc, ready=sc['alone_12']['followed'] == 1.0, bar='all 12 training slices followed (RMSE < 0.25)')
    return p, hist, meta


WAVE_TESTS = dict(alone_12=([12], 912), alone_24=([24], 924), ports_every6_24=([6] * 4, 9124), alone_96=([96], 996), ports_every6_96=([6] * 16, 9196))


@torch.no_grad()
def wave_score(p, job, pieces, seed, B=64):
    """share of part slices whose arrow x follows the designed wave (RMSE < 0.25), as fieldport.score; and the tail's amplitude"""
    os.environ['CODE'] = 'dip'; sys.path.insert(0, PT.RIB); import fieldport as FP
    rng = np.random.default_rng(seed); kinds = chain_kinds(pieces); jobs = [None] + ['port' if kk == 'F' else job for kk in kinds[1:]]
    T = len(kinds) + FP.WARM + FP.TAIL; P, ph, clock = FP.make_clock(B, T, rng); Y, start = FP.design(P, ph, jobs, T); m = FP.mask(start, T)
    out = chain_run(p, kinds, clock[0]); di = [i for i, kk in enumerate(kinds) if kk == 'P']
    rmse = torch.sqrt((((out - Y[..., 0]) ** 2) * m[None]).sum((0, 1)) / (m.sum(0) * B))[di]
    amp = float(torch.sqrt(2 * (out[:, -FP.TAIL:, di[-1]] ** 2).mean()))
    return dict(followed=float((rmse < TOL).float().mean()), tail=bool(rmse[-1] < TOL), rmse_median=float(rmse.median()), amp_tail=round(amp, 3))


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 31); net = FP.FieldPart(SEED) if FIELD else Part(SEED); t0 = time.time()
    if FIELD and os.environ.get('INIT'):                      # INIT=<field part>: start from a shelf field part (compounding school)
        net.load_state_dict(FP.load(os.environ['INIT']).state_dict()); net.requires_grad_(True)
    steps = int(os.environ.get('STEPS', dict(relay=4000, seek=2000, leg=1500, antenna=2000, mult=3000, angle=2000, nangle=2000, wave_body=4000, wave_invert=4000)[JOB]))
    p, hist, meta = dict(relay=school_relay, seek=school_seek, leg=school_leg, antenna=school_antenna, mult=school_mult, angle=school_angle, nangle=school_nangle,
                         wave_body=school_wave, wave_invert=school_wave)[JOB](net, rng, steps)
    meta['minutes'] = round((time.time() - t0) / 60, 1); meta['log'] = 'LOG 2026-12-08 10:34 (design)'
    meta['version'] = VER.strip('_') or 'v1'; nm = f'{JOB}{VER}{"_avg" if AVG else ""}{"_field" if FIELD else ""}{"_arc" if ARC else ""}{os.environ.get("TAG", "")}_s{SEED}'
    if AVG: meta.update(rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05', log='LOG 2026-12-08 (shelf retrain with averaging)')
    if FIELD:
        meta.update(field=True, rule='field part: sampled afresh at any density, even field slices, averaged links, schooled at 0.5-3x, jitter 0.05')
        if ARC: meta.update(arc=True, rule='field part with ARC links (each point stands for its arc, read at >= 2x; legwhy.GroupStrip, Q=auto), no jitter, schooled at 0.5-3x', ready=False, meets_school_bar=meta['ready'])
        FP.save(nm, p, meta)
    else: lib.save(nm, p, meta)
    json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/school_{nm}.json', 'w'), indent=1)
    print(f'{nm}: ready {meta["ready"]} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()
