"""Seamless composition of point-cloud volumes (owner, 2026-12-07: "a method that those volumes can be seamlessly composed").
Two experiments, run together: (1) SHARED DISTANCE CURVE: train schools under one common distance -> strength curve, place two trained
volumes one on top of the other and test with no glue at all; (2) MEMBRANE: freeze both volumes and train only the POSITIONS of a thin
layer of new points at the seam. Baselines: a glue layer (a learned map from A's column to B's input, the usual adapter) and a volume
trained from scratch on the composed task. Diagnostics: hand-off (A's answer thresholded and given to B as a board: the best a chain
can do) and a one-way merge (B cannot talk back to A: isolates the cross-talk at the seam).

THE VOLUME (owner's rule: no wires; a link's strength comes from distance through a curve; training moves the points).
  Above every board cell sits the same motif of K points (one rule everywhere). Point j speaks to point i with strength
        W_ij = s_j * f(d_ij),   f(d) = sum_k h_k exp(-((d - c_k) / 0.3)^2)  for d < 1.8 (0 beyond),  c = 0, 0.45, 0.9, 1.35
  d is measured between positions, across neighbouring cells too. Per point: position (3), speaking strength s, bias. f is the CURVE.
  Curve modes:  own    - every school learns its own 4 heights h (from the same start);
                shared - every school uses one common curve, frozen (learned once by a 'curve school': Life, seed 0, mode own).
  When two volumes with different curves meet, a point listens with its own volume's curve.
  Dynamics: x <- (1 - 0.5) x + 0.5 tanh(sum_j W_ij x_j + bias) (+ noise 0.05 while training); input points are held at +-1.

SOCKETS. A school has input points at depth 0 and output points ('ports') at depth 1.2, at fixed places in the cell. Inputs and
ports speak with strength 1, so a port looks to the next volume exactly like a board cell. Composing = put B 1.2 higher, so B's input
points fall exactly on A's ports; A's ports then ARE B's inputs (B's input points are removed). Nothing else is done.
  life      : input = the board cell (centre); port = 1 point (centre): next Life state.
  count     : input = the board cell; ports = 9 points (centre: own state; ring of 8, radius 0.3: 'count >= k', k = 1..8).
  fromcount : inputs = the 9 points of the count port; port = 1 point: next Life state.
Tasks:  T1  life -> life   (A = Life school seed s, B = Life school seed s % 3 + 1): target = two Life steps.
        T2  count -> fromcount (both seed s): target = one Life step.

  python compose.py curve                      -> runs/cmp_curve.pt (the common curve)
  python compose.py school <life|count|fromcount> <own|shared> <seed>   -> runs/cmp_<school>_<mode>_<seed>.pt, JSON line
  python compose.py scratch <T1|T2> <own|shared> <seed>                 -> JSON line (a 32-point volume trained on the composed task)
  python compose.py compose <T1|T2> <own|shared> <seed>                 -> JSON line: parents, hand-off, merges, membrane, glue
Lines go to results/compose_runs.jsonl."""
import sys, json, os, time, math
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from ca import boards, ca_step
from counter import counts
torch.set_num_threads(int(os.environ.get('THREADS', '1')))

H, R, REACH, BW, NOISE = 16, 2, 1.8, 0.3, 0.05
ZV = float(os.environ.get('ZV', '1.2')); GAP = float(os.environ.get('GAP', '0.1')); GAPB = float(os.environ.get('GAPB', str(GAP))); GAPT = float(os.environ.get('GAPT', str(GAP)))   # clearance below / above   # socket depth; free points keep >= GAP from both socket planes
ALPHA = float(os.environ.get('ALPHA', '0.5')); LISTEN = int(os.environ.get('LISTEN', '1')); PERPT = int(os.environ.get('PERPT', '1')); LOSS = os.environ.get('LOSS', 'bce')
NB = int(os.environ.get('NB', '4')); CB = torch.linspace(0, 1.35 * (NB - 1) / 3 if NB == 4 else 1.6, NB); BW = 0.3 if NB == 4 else 1.6 / (NB - 1)
K = int(os.environ.get('K', '16')); STEPS = int(os.environ.get('STEPS', '2500')); GSTEPS = int(os.environ.get('GSTEPS', '600'))
TS = tuple(int(x) for x in os.environ.get('TS', '8,16').split(',')); TM = tuple(int(x) for x in os.environ.get('TM', '24,32').split(','))                       # settle counts scored: a school; a merged pair
g_ = torch.arange(-R, R + 1).float(); OFF = torch.stack([g_[None].expand(2 * R + 1, -1), g_[:, None].expand(-1, 2 * R + 1), torch.zeros(2 * R + 1, 2 * R + 1)], -1)
RING = [(0.0, 0.0)] + [(0.4 * math.cos(2 * math.pi * k / 8), 0.4 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
LAYOUT = {'life': ([(0.0, 0.0)], [(0.0, 0.0)]), 'count': ([(0.0, 0.0)], RING), 'fromcount': (RING, [(0.0, 0.0)])}   # (inputs, ports)
CURVE0 = torch.randn(NB, generator=torch.Generator().manual_seed(12345)) * 0.5      # same starting curve for every school
tt = lambda a: torch.tensor(a, dtype=torch.float32)
OUT = 'results/compose_runs.jsonl'
REST_S, REST_M = 32, 48            # extra settle counts reported (not trained): does it rest?


def bands(d): return torch.exp(-((d[..., None] - CB) / BW) ** 2) * (d[..., None] < REACH)[..., :1].float()


def kernel(P, s, C, link=None, l=None):
    """P [N,3] positions, s [N] speaking strengths, C [N,4] each point's listening curve -> conv kernel [N, N, 5, 5]"""
    rel = P[None, :, None, None] + OFF[None, None] - P[:, None, None, None]; d = rel.norm(dim=-1)
    W = (bands(d) * C[:, None, None, None]).sum(-1) * s[None, :, None, None]
    if l is not None: W = W * l[:, None, None, None]
    W = W * (1 - torch.eye(len(P))[:, :, None, None] * (OFF.norm(dim=-1) == 0))
    return W if link is None else W * link[:, :, None, None]


def settle(ps, inp, Ts, noise=0.0, link=None, before=None, k=0, hold=None, hk=0):
    """ps: point set dict (P, s, b, C, clamp bool [N]); inp [B, Nin, H, H] values of the clamped points (in order) -> {T: x}
    before, k: the clamped points hold `before` for the first k settles and `inp` after (late or changing input)"""
    Wk = kernel(ps['P'], ps['s'], ps['C'], link, ps.get('l')); cl = ps['clamp']; N = len(cl); B = inp.shape[0]
    x = inp.new_zeros(B, N, H, H); x[:, cl] = inp; bias = ps['b'].view(1, N, 1, 1); free = (~cl).float().view(1, N, 1, 1); out = {}
    if k: x[:, cl] = before
    for t in range(1, max(Ts) + 1):
        if k and t == k + 1: x[:, cl] = inp
        pre = Fn.conv2d(Fn.pad(x, (R, R, R, R), mode='circular'), Wk) + bias
        xn = (1 - ALPHA) * x + ALPHA * torch.tanh(pre)
        if noise: xn = xn + noise * torch.randn_like(xn)
        x = free * xn + (1 - free) * x
        if hold is not None and t <= hk: x = x * (~hold).float().view(1, N, 1, 1)   # delay: the held points stay silent for hk settles
        if t in Ts: out[t] = x
    return out


MS = int(os.environ.get('MS', '4'))      # points per cell in a standard port slice


class Slice(nn.Module):
    """STANDARD PORT (owner, 2026-12-07 "yes" to a frozen shared slice): MS points per cell around a socket, at depth offsets within
    +-0.35 of it, with their own speaking strength, bias, listening gain and listening offsets. Learned once by a reference school
    ('portref'), then frozen and placed at the ends of every part that uses that socket."""
    def __init__(self, seed, m=MS):
        super().__init__(); g = torch.Generator().manual_seed(seed)
        self.xy = nn.Parameter(torch.rand(m, 2, generator=g) - 0.5); self.zo = nn.Parameter(torch.randn(m, generator=g) * 0.5)
        self.s = nn.Parameter(torch.randn(m, generator=g) * 0.3); self.b = nn.Parameter(torch.randn(m, generator=g) * 0.1)
        self.l = nn.Parameter(torch.ones(m)); self.dc = nn.Parameter(torch.randn(m, NB, generator=g) * 0.3)

    def pts(self, z0): return torch.cat([self.xy, (z0 + 0.35 * torch.tanh(self.zo))[:, None]], 1)


PORTFILE = lambda layout: f"runs/cmp_port_{'life' if len(layout) == 1 else 'ring'}.pt"


def load_slice(layout, seed=0):
    sl = Slice(seed); sl.load_state_dict(torch.load(PORTFILE(layout))); [p.requires_grad_(False) for p in sl.parameters()]; return sl


class School(nn.Module):
    def __init__(self, kind, mode, seed, k=K, zhi=ZV):
        super().__init__(); g = torch.Generator().manual_seed(seed); self.kind, self.mode, self.zhi = kind, mode, zhi
        ins, ports = LAYOUT[kind] if kind in LAYOUT else LAYOUT['life']; self.nin, self.npt = len(ins), len(ports)
        self.register_buffer('pin', torch.tensor([[x, y, 0.0] for x, y in ins])); self.register_buffer('ppt', torch.tensor([[x, y, zhi] for x, y in ports]))
        self.xy = nn.Parameter(torch.rand(k, 2, generator=g) - 0.5); self.zr = nn.Parameter(torch.randn(k, generator=g))
        self.s = nn.Parameter(torch.randn(k, generator=g) * float(os.environ.get('SINIT', '0.3'))); self.b = nn.Parameter(torch.randn(k, generator=g) * 0.1); self.pb = nn.Parameter(torch.zeros(self.npt))
        self.l = nn.Parameter(torch.ones(k)); self.pl = nn.Parameter(torch.ones(self.npt))   # listening gain per point (LISTEN=1) - a property of the point, not of a link
        if not LISTEN: self.l.requires_grad_(False); self.pl.requires_grad_(False)
        if mode in ('shared', 'std', 'stdref', 'track', 'gap', 'gap2'): self.register_buffer('curve', torch.load('runs/cmp_curve.pt'))
        else: self.curve = nn.Parameter(CURVE0.clone())
        self.perpt = PERPT
        if PERPT: self.dc = nn.Parameter(torch.randn(k + self.npt, NB, generator=g) * 0.3)   # each point's own listening profile = curve + its own offsets
        self.sb = self.st = None                                                   # standard port slices at the bottom (inputs) and top (ports)
        if mode == 'std': self.sb, self.st = load_slice(ins), load_slice(ports)
        if mode == 'stdref':                                                       # reference school that learns a standard slice
            if len(ports) == len(ins): self.sb = self.st = Slice(7)               # same socket at both ends: one slice, used twice
            else: self.sb, self.st = load_slice(ins), Slice(7)

    def free_pos(self): return torch.cat([self.xy, (GAPB + (self.zhi - GAPB - GAPT) * torch.sigmoid(self.zr))[:, None]], 1)

    def points(self, dz=0.0, with_inputs=True):
        """inputs (clamped), [bottom slice], free points, [top slice], ports; z shifted by dz. Without inputs the bottom slice goes too
        (in a merge it coincides with the top slice of the volume below)."""
        k = len(self.s); one = torch.ones; z0 = lambda n: torch.zeros(n)
        G = []   # groups: (P, s, b, l, dc, clamp)
        if with_inputs:
            G.append((self.pin, one(self.nin), z0(self.nin), one(self.nin), torch.zeros(self.nin, NB), one(self.nin, dtype=torch.bool)))
            if self.sb is not None: sl = self.sb; G.append((sl.pts(0.0), sl.s, sl.b, sl.l, sl.dc, torch.zeros(len(sl.s), dtype=torch.bool)))
        G.append((self.free_pos(), self.s, self.b, self.l, self.dc[:k] if self.perpt else torch.zeros(k, NB), torch.zeros(k, dtype=torch.bool)))
        if self.st is not None: sl = self.st; G.append((sl.pts(self.zhi), sl.s, sl.b, sl.l, sl.dc, torch.zeros(len(sl.s), dtype=torch.bool)))
        G.append((self.ppt, one(self.npt), self.pb, self.pl, self.dc[k:] if self.perpt else torch.zeros(self.npt, NB), torch.zeros(self.npt, dtype=torch.bool)))
        P, s, b, l, dc, clamp = (torch.cat(x) for x in zip(*G)); P = P + torch.tensor([0, 0, dz])
        return dict(P=P, s=s, b=b, l=l, C=self.curve[None] + dc, clamp=clamp)

    def forward(self, inp, Ts=TS, noise=0.0, before=None, k=0):
        o = settle(self.points(), inp, Ts, noise, before=before, k=k); return {t: x[:, -self.npt:] for t, x in o.items()}


def cat_ps(*ps):
    return {k: torch.cat([p[k] if k in p else torch.ones(len(p['s'])) for p in ps]) for k in ('P', 's', 'b', 'l', 'C', 'clamp')}


# ---------------------------------------------------------------- data
def board_in(X): return tt(2 * X.astype(np.float32) - 1)[:, None]                                   # [B,1,H,H]


def count_code(X):
    X = X.astype(np.float32); n = counts(X); return tt(np.stack([2 * X - 1] + [2 * (n >= k) - 1 for k in range(1, 9)], 1))   # [B,9,H,H]


def batch(task, rng, n=64):
    """-> (input to the first volume, target of the chain, extra) ; tasks: school kinds and T1/T2"""
    X, Y = boards(rng, n, H, 'life')
    if task == 'life': return board_in(X), board_in(Y)
    if task == 'copy': return board_in(X), board_in(X)
    if task == 'count': return board_in(X), count_code(X)
    if task == 'fromcount': return count_code(X), board_in(Y)
    if task == 'T1': return board_in(X), board_in(ca_step(Y, 'life'))
    if task == 'T2': return board_in(X), board_in(Y)


TEST = {t: batch(t, np.random.default_rng(999), 256) for t in ('copy', 'life', 'count', 'fromcount', 'T1', 'T2')}


def score(out, Y):
    """out, Y [B,P,H,H]; -> % wrong cells, % boards with every cell right"""
    w = (torch.sign(out) != torch.sign(Y)); return dict(err=round(100 * w.float().mean().item(), 3), boards=round(100 * (~w.flatten(1).any(1)).float().mean().item(), 1))


def loss_of(outs, Y):
    if LOSS == 'mse': return sum(((o - Y) ** 2).mean() for o in outs.values())
    return sum(-torch.log(((1 + Y * o.clamp(-1, 1)) / 2).clamp_min(1e-4)).mean() for o in outs.values())   # cross-entropy on (x + 1) / 2


def fit(params, fn, task, steps, seed, lr=float(os.environ.get('LR', '1e-2'))):
    params = list(params)
    opt = torch.optim.Adam(params, lr); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps); rng = np.random.default_rng(seed)
    for it in range(steps):
        X, Y = batch(task, rng); l = loss_of(fn(X, True), Y); opt.zero_grad(); l.backward(); torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sch.step()


def evaluate(fn, task, Ts):
    X, Y = TEST[task]
    with torch.no_grad(): o = fn(X, False)
    return {str(t): score(o[t], Y) for t in Ts}


# ---------------------------------------------------------------- composition of A (below) and B (on top)
def merged(A, B, extra=None, oneway=False):
    pa, pb = A.points(), B.points(dz=A.zhi, with_inputs=False); parts = [pa, pb] + ([extra] if extra is not None else [])
    ps = cat_ps(*parts); link = None
    if oneway:   # A's points and ports do not hear B (nor the membrane)
        na = len(pa['s']); link = torch.ones(len(ps['s']), len(ps['s'])); link[:na, na:] = 0
    return ps, link


def merged_fn(A, B, extra_fn=None, oneway=False, delay=0, only_port=False):
    """delay: B's points (and the membrane) are held silent for `delay` settles (a delay layer / clock); only_port: B hears nothing of A
    but A's ports (diagnostic: no cross-talk). Settle counts are shifted by the delay."""
    def fn(X, train):
        ps, link = merged(A, B, extra_fn() if extra_fn else None, oneway or only_port); na = len(A.points()['s']); N = len(ps['s'])
        if only_port: link[na:, :na] = 0; link[na:, na - A.npt:na] = 1
        hold = None
        if delay: hold = torch.zeros(N, dtype=torch.bool); hold[na:] = True
        Ts = tuple(t + delay for t in (TM if train else TM + (REST_M,)))
        o = settle(ps, X, Ts, NOISE if train else 0.0, link, hold=hold, hk=delay); o = {t - delay: x for t, x in o.items()}
        na = len(A.points()['s']); nb = len(B.points(with_inputs=False)['s']); return {t: x[:, na + nb - B.npt: na + nb] for t, x in o.items()}
    return fn


def handoff_fn(A, B, glue=None):
    """A settles, its column (glue) or its thresholded ports (no glue) become B's clamped inputs"""
    def fn(X, train):
        oa = settle(A.points(), X, (TS[1],), NOISE if train else 0.0)[TS[1]]
        if glue is None: inp = torch.sign(oa[:, -A.npt:])
        else: inp = torch.tanh(Fn.conv2d(oa[:, A.nin:], glue[0]) + glue[1].view(1, -1, 1, 1))
        ob = settle(B.points(), inp, TS, NOISE if train else 0.0); return {TM[i]: ob[t][:, -B.npt:] for i, t in enumerate(TS)}
    return fn


def late_test(m):
    """% wrong when the true input arrives after k settles of zeros (k = 2, 4, 8), scored k + 16 settles in (does the volume latch?)"""
    X, Y = TEST[m.kind]; X, Y = X[:128], Y[:128]; out = {}
    with torch.no_grad():
        for k in (2, 4, 8): o = m(X, (k + 16,), before=torch.zeros_like(X), k=k)[k + 16]; out[str(k)] = score(o, Y)
    return out


def load_school(kind, mode, seed):
    m = School(kind, mode, seed); m.load_state_dict(torch.load(f'runs/cmp_{kind}_{mode}_{seed}.pt')); [p.requires_grad_(False) for p in m.parameters()]; return m


def emit(d):
    print(json.dumps(d), flush=True); open(OUT, 'a').write(json.dumps(d) + '\n')


def main():
    cmd = sys.argv[1]; t0 = time.time()
    if cmd == 'curve':
        torch.manual_seed(0); m = School('life', 'own', 0); fit(m.parameters(), lambda X, tr: m(X, TS, NOISE if tr else 0), 'life', STEPS, 0)
        torch.save(m.curve.detach().clone(), 'runs/cmp_curve.pt'); emit(dict(cmd='curve', curve=m.curve.tolist(), life=evaluate(lambda X, tr: m(X, TS + (REST_S,)), 'life', TS + (REST_S,)), sec=round(time.time() - t0)))
        return
    if cmd == 'portref':   # python compose.py portref <life|count>: learn a standard port slice (seed 0, shared curve), save it
        kind = sys.argv[2]; torch.manual_seed(0); m = School(kind, 'stdref', 0)
        fit([p for p in m.parameters() if p.requires_grad], lambda X, tr: m(X, TS, NOISE if tr else 0), kind, STEPS, 0)
        ins, ports = LAYOUT[kind]; torch.save(m.st.state_dict(), PORTFILE(ports))
        emit(dict(cmd='portref', kind=kind, score=evaluate(lambda X, tr: m(X, TS + (REST_S,)), kind, TS + (REST_S,)), slice_pos=np.round(m.st.pts(m.zhi).detach().numpy(), 3).tolist(), sec=round(time.time() - t0)))
        return
    if cmd == 'school':
        kind, mode, seed = sys.argv[2], sys.argv[3], int(sys.argv[4]); torch.manual_seed(seed); m = School(kind, mode, seed)
        if mode in ('track', 'gap', 'gap2'):   # TRACK (2026-12-07 20:30): the input arrives late or changes: for the first k settles (k = 0..8, random per
            # batch) the input points hold zeros or another board, so the volume must follow its current input, not latch on what it saw first
            def tfn(X, tr):
                if not tr: return m(X, TS)
                k = int(np.random.randint(0, 9)); bef = torch.zeros_like(X) if np.random.rand() < 0.5 else X[torch.randperm(X.shape[0])]
                return m(X, TS, NOISE, before=bef, k=k)
            np.random.seed(seed); fit([p for p in m.parameters() if p.requires_grad], tfn, kind, STEPS, seed)
        else: fit([p for p in m.parameters() if p.requires_grad], lambda X, tr: m(X, TS, NOISE if tr else 0), kind, STEPS, seed)
        torch.save(m.state_dict(), f'runs/cmp_{kind}_{mode}_{seed}.pt'); z = m.free_pos()[:, 2].detach()
        emit(dict(cmd='school', kind=kind, mode=mode, seed=seed, steps=STEPS, score=evaluate(lambda X, tr: m(X, TS + (REST_S,)), kind, TS + (REST_S,)), curve=m.curve.tolist(),
                  late=late_test(m), z_sorted=sorted(round(v, 2) for v in z.tolist()), sec=round(time.time() - t0)))
        return
    task, mode, seed = sys.argv[2], sys.argv[3], int(sys.argv[4]); torch.manual_seed(seed)
    if cmd == 'scratch':
        target = 'T1' if task == 'T1' else 'T2'; m = School('life', mode, 100 + seed, k=2 * K, zhi=2 * ZV); st = int(os.environ.get('SSTEPS', str(2 * STEPS)))
        fit([p for p in m.parameters() if p.requires_grad], lambda X, tr: m(X, TM, NOISE if tr else 0), target, st, 100 + seed)
        emit(dict(cmd='scratch', task=task, mode=mode, seed=seed, steps=st, score=evaluate(lambda X, tr: m(X, TM + (REST_M,)), target, TM + (REST_M,)), sec=round(time.time() - t0))); return
    # compose
    if task == 'T1': A, B = load_school('life', mode, seed), load_school('life', mode, seed % 3 + 1)
    else: A, B = load_school('count', mode, seed), load_school('fromcount', mode, seed)
    r = dict(cmd='compose', task=task, mode=mode, seed=seed)
    TR = TS + (REST_S,); r['late_parentB'] = late_test(B); r['parentA'] = evaluate(lambda X, tr: A(X, TR), A.kind, TR); r['parentB'] = evaluate(lambda X, tr: B(X, TR), B.kind, TR)
    r['handoff'] = evaluate(handoff_fn(A, B), task, TM)
    TMR = TM + (REST_M,); r['merge'] = evaluate(merged_fn(A, B), task, TMR)                    # experiment 1: zero-shot, no glue
    r['merge_oneway'] = evaluate(merged_fn(A, B, oneway=True), task, TMR)
    r['merge_delay'] = evaluate(merged_fn(A, B, delay=16), task, TMR)                            # the owner's delay layer: B silent for 16 settles
    r['merge_delay_portonly'] = evaluate(merged_fn(A, B, delay=16, only_port=True), task, TMR)   # diagnostic: delay and no cross-talk
    # experiment 2: membrane of M new points per cell; only their positions are trained
    M = int(os.environ.get('M', '4')); gm = torch.Generator().manual_seed(seed)
    mxy = nn.Parameter(torch.rand(M, 2, generator=gm) - 0.5); mz = nn.Parameter(torch.randn(M, generator=gm) * 0.5)
    msp = torch.tensor([1.0, -1.0] * (M // 2)); C = A.curve
    mem = lambda: dict(P=torch.cat([mxy, (A.zhi + 0.6 * torch.tanh(mz))[:, None]], 1), s=msp, b=torch.zeros(M), C=C[None].expand(M, -1), clamp=torch.zeros(M, dtype=torch.bool))
    mf = merged_fn(A, B, mem); r['membrane_start'] = evaluate(mf, task, TMR); fit([mxy, mz], mf, task, GSTEPS, 500 + seed, lr=1e-2); r['membrane'] = evaluate(mf, task, TMR)
    r['membrane_pos'] = np.round(mem()['P'].detach().numpy(), 3).tolist(); r['membrane_numbers'] = 3 * M
    # baseline: glue layer from A's whole column (free points + ports) to B's inputs, A and B frozen, no geometric contact
    nA = len(A.points()['s']) - A.nin; gw = nn.Parameter(torch.randn(B.nin, nA, 1, 1, generator=gm) * 0.1); gb = nn.Parameter(torch.zeros(B.nin))
    gf = handoff_fn(A, B, (gw, gb)); fit([gw, gb], gf, task, GSTEPS, 600 + seed, lr=3e-2); r['glue'] = evaluate(gf, task, TM); r['glue_numbers'] = gw.numel() + gb.numel()
    r['sec'] = round(time.time() - t0); emit(r)


if __name__ == '__main__':
    main()
