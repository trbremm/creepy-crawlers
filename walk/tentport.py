"""Tentacle parts with a standard port (owner 2026-12-08: "We need to start porting the tentacle volumes").

Today the touch school and the bend cell are joined by hand-written glue (tentcomb.py): the touch school's argmax guess (one segment,
one side) is turned into numbers that every bend cell gets (where the touch ends relative to me, in m / REACH; side). That glue reads
the whole arm at once. Here the two parts meet at a PORT instead: one standard field along the arm, one slot per segment, that the
sender writes from each segment's own cell and the receiver reads at each segment's own cell. Nothing else passes between them.

The port ("touch spot", metric, labelled by design):
  slot k (segment k, centre at depth z_k = (k + 0.5) SL) holds 2 numbers:
    presence  g_k = exp(-((z_k - z_touch) / W)^2 / 2), W = 0.1 m      a smooth spot (the sphere lesson: spots, not points)
    side      side * g_k                                               the sign says the side (as the phase code)
  It is set in metres, not segments, so one convention serves 8, 12, 16 and 24 segments. Zero everywhere = "no touch".
Sender (touch part): the touch school (tenttouch.py), frozen, plus a small per-cell head (HID -> 16 -> 2) trained to write the port
  from its own cell's final state only (the label: the designed field). Heads for the 8-segment school on 8 segments, for the
  16-segment school on 12 and 16; 24 never trained.
Receiver (bend part): a fresh shared cell, as tentcomb's bend cell, but its only touch input is its own port slot (plus its own
  segment length, a body fact). It copies the scale-free rule by DAgger. Trained to TRACK the port (the composition lesson of
  2026-12-07/08: parts that latch onto early input do not join): in training the port may come late, or first point at a wrong
  spot and then move, and the teacher follows the port as it is at each tick. Small port noise in training.
Board: any sender seed x any receiver seed, joined through the port with no training together, on 8 / 12 / 16 / 24 segments.

  python tentport.py heads                       sender heads, seeds 1-3 -> runs/tport_head{_n16}_<s>.pt, results/feel/tport_heads.json
  SEED=1 python tentport.py bend                 receiver -> runs/tport_bend_<s>.pt, results/feel/tport_bend_<s>.json
  python tentport.py boards                      every pairing and control -> results/feel/tport_boards.json
"""
import os, sys, json, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentfeel as F
import tentacle as tt
import tenttouch as tc
import tentcomb as C
import torch, torch.nn as nn
E = os.environ.get
OUT = F.OUT
W = float(E('PORTW', '0.1'))           # spot width (m)
NP = 2                                 # port numbers per segment
TAG = E('TAG', '')


# ---------------------------------------------------------------- the port standard
def spot(n, I):
    """designed port field (n, 2) for touch I (seg, along, side) on an n-segment arm; I None -> zeros"""
    if I is None: return np.zeros((n, NP), np.float32)
    sl = tt.LENGTH / n; z = (np.arange(n) + 0.5) * sl; zt = (I['seg'] + I['along']) * sl
    g = np.exp(-0.5 * ((z - zt) / W) ** 2); return np.stack([g, I['side'] * g], 1).astype(np.float32)


def decode(P):
    """read a port the way a person would (for checks only; no part uses this): peak slot and side"""
    k = int(np.argmax(P[:, 0])); return dict(seg=k, side=1 if P[k, 1] >= 0 else -1, peak=float(P[k, 0]))


# ---------------------------------------------------------------- sender: touch school + per-cell port head
def school(n, gseed):
    net = tc.Brain(); net.load_state_dict(torch.load(f'{HERE}/runs/ttouch2{"_n16" if n != 8 else ""}_shared_{gseed}.pt')); net.eval(); return net


@torch.no_grad()
def cell_states(net, skin):
    """final per-cell states (B, n, HID) of the touch school (its forward pass, stopped before the read-outs)"""
    B, T, n, _ = skin.shape; h = skin.new_zeros(B, n, tc.HID); z = skin.new_zeros(B, 1, tc.HID)
    for t in range(T):
        nb = torch.cat([torch.cat([z, h[:, :-1]], 1), torch.cat([h[:, 1:], z], 1)], 2); m = net.msg(nb)
        h = net.cells[0](torch.cat([skin[:, t], m], 2).reshape(B * n, -1), h.reshape(B * n, -1)).reshape(B, n, tc.HID)
    return h


class Head(nn.Module):
    def __init__(self): super().__init__(); self.f = nn.Sequential(nn.Linear(tc.HID, 16), nn.Tanh(), nn.Linear(16, NP), nn.Tanh())

    def forward(self, h): return self.f(h)


def skins(n, count, seed):
    """touches and their skin readings (double press), the touch school's world"""
    C.set_n(n); rng = np.random.default_rng(seed); S, P = [], []
    for _ in range(count):
        p = tc.sample(rng, n, F.SEGS); sk, _ = tc.episode(**p, rng=rng); S.append(sk.astype(np.float32)); P.append(p)
    return np.stack(S), P


def heads():
    torch.set_num_threads(int(E('THREADS', '4'))); res = {}; t0 = time.time()
    plan = {'': (8,), '_n16': (12, 16)}
    data = {n: skins(n, int(E('NHEAD', '3000')), 91_000 + n) for n in (8, 12, 16)}
    test = {n: skins(n, 500, 92_000 + n) for n in (8, 12, 16, 24)}
    print('skins made', f'{time.time() - t0:.0f}s', flush=True)
    for suf, ns in plan.items():
        for g in (1, 2, 3):
            torch.manual_seed(g); net = school(8 if suf == '' else 16, g); hd = Head(); opt = torch.optim.Adam(hd.parameters(), lr=3e-3)
            Hs = {n: cell_states(net, torch.from_numpy(data[n][0])) for n in ns}; Ys = {n: torch.from_numpy(np.stack([spot(n, p) for p in data[n][1]])) for n in ns}
            for it in range(int(E('HSTEPS', '3000'))):
                n = ns[it % len(ns)]; idx = torch.randint(0, len(Hs[n]), (128,)); loss = ((hd(Hs[n][idx]) - Ys[n][idx]) ** 2).mean()
                opt.zero_grad(); loss.backward(); opt.step()
            torch.save(hd.state_dict(), f'{HERE}/runs/tport_head{suf}_{g}{TAG}.pt'); r = {}
            for n in ((8,) if suf == '' else (12, 16, 24)):
                S, P = test[n]; Y = np.stack([spot(n, p) for p in P]); Q = hd(cell_states(net, torch.from_numpy(S))).detach().numpy()
                dec = [decode(q) for q in Q]; sl = tt.LENGTH / n
                r[n] = dict(mse=float(((Q - Y) ** 2).mean()), seg_right=float(np.mean([d['seg'] == p['seg'] for d, p in zip(dec, P)])),
                            within_10cm=float(np.mean([abs((d['seg'] + 0.5) * sl - (p['seg'] + p['along']) * sl) <= 0.1 for d, p in zip(dec, P)])),
                            side_right=float(np.mean([d['side'] == p['side'] for d, p in zip(dec, P)])), peak=float(np.mean([d['peak'] for d in dec])))
                print(f'head{suf} seed {g} n {n}', json.dumps(r[n]), flush=True)
            res[f'head{suf}_{g}'] = r
    json.dump(res, open(f'{OUT}/tport_heads{TAG}.json', 'w'), indent=1)


def sender_port(n, gseed, ps, pseed=0):
    """the sender's port for these touches on an n-segment arm (skin made as in tentcomb.guesses16)"""
    rng = np.random.default_rng(gseed + 900 + pseed); S = []
    for p in ps:
        sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); S.append(sk.astype(np.float32))
    net = school(n, gseed); hd = Head(); hd.load_state_dict(torch.load(f'{HERE}/runs/tport_head{"_n16" if n != 8 else ""}_{gseed}{E("HEADTAG", "")}.pt'))
    with torch.no_grad(): return np.concatenate([hd(cell_states(net, torch.from_numpy(np.stack(S[i:i + 100])))).numpy() for i in range(0, len(S), 100)])


# ---------------------------------------------------------------- receiver: the bend cell that reads only its port slot
H, M = int(E('BH', '16')), int(E('BM', '3'))
NI = 6 + 2 * M + NP + 1 + 1; NO = 2 + 2 * M


class Net(nn.Module):
    def __init__(self):
        super().__init__(); self.l1 = nn.Linear(NI, H); self.l2 = nn.Linear(H, NO)

    def step(self, own, port, sl, up, down):    # own (B, n, 6), port (B, n, 2), sl (B, n, 1); up / down: last tick's messages
        z = own.new_zeros(own.shape[0], 1, M); above = torch.cat([z, down[:, :-1]], 1); below = torch.cat([up[:, 1:], z], 1)
        X = torch.cat([own, above, below, port, sl, torch.ones_like(own[..., :1])], 2); o = torch.tanh(self.l2(torch.tanh(self.l1(X))))
        return (o[..., :2] + 1) / 2, o[..., 2:2 + M], o[..., 2 + M:]


class Schedule:
    """the port as a function of the tick: on from `on`; before that zeros, or a wrong spot if `wrong` is given"""
    def __init__(self, n, port, on=0, wrong=None): self.port, self.on, self.wrong = port, on, wrong; self.zero = np.zeros((n, NP), np.float32)

    def __call__(self, t): return self.port if t >= self.on else (self.wrong if self.wrong is not None else self.zero)


class PortCell:
    def __init__(self, net, sched, noise=0.0, rng=None):
        self.net, self.sched, self.noise, self.rng = net, sched, noise, rng; self.up = self.down = torch.zeros(1, F.N, M)
        self.sl = torch.full((1, F.N, 1), F.SL / 0.2)

    def __call__(self, W_, own, P, t):
        pt = self.sched(t)
        if self.noise: pt = pt + self.noise * self.rng.standard_normal(pt.shape).astype(np.float32)
        with torch.no_grad(): a, self.up, self.down = self.net.step(torch.tensor(own, dtype=torch.float32)[None], torch.tensor(pt)[None], self.sl, self.up, self.down)
        a = a[0].numpy(); return np.concatenate([a[:, 0], a[:, 1]])


class Teacher:
    """the scale-free rule, following the touch the port shows at this tick (true touch, or the wrong one before the switch, or none)"""
    def __init__(self, info_at): self.info_at = info_at; self.cache = {}

    def __call__(self, W_, own, P, t):
        I = self.info_at(t); key = None if I is None else (I['seg'], round(I['along'], 4), I['side'])
        if key not in self.cache:
            q = np.zeros(F.N)
            if I is not None:
                d = np.arange(F.N) * F.SL - C.zend(I); q = np.where((d > -1e-9) & (d < C.REACH - 1e-9), -I['side'] * min(tt.JMAX, C.KAPPA * F.SL), 0.0)
            self.cache[key] = q
        return F.acts_for(self.cache[key], W_)


def plan_episode(n, p, rng, track=True):
    """training plan for one touch: the port schedule and the matching teacher. track: half on at once, a quarter late, a quarter wrong then moved"""
    port = spot(n, p); u = rng.random() if track else 0.0; on = 0; wrong = None; wI = None
    if u >= 0.5:
        on = int(rng.uniform(0.1, 0.5) / F.DTT)
        if u >= 0.75:
            segs = [k for k in F.SEGS if k != p['seg']]; wI = dict(seg=int(rng.choice(segs)), along=float(rng.uniform(0.15, 0.85)), side=int(rng.choice([-1, 1]))); wrong = spot(n, wI)
    info_at = lambda t: p if t >= on else wI
    return Schedule(n, port, on, wrong), Teacher(info_at)


class Recorder:
    def __init__(self, net, sched, teacher, beta, rng, noise):
        self.sched, self.teacher, self.beta, self.rng = sched, teacher, beta, rng; self.cell = PortCell(net, sched, noise, rng) if net is not None else None
        self.S, self.Pt, self.A = [], [], []

    def __call__(self, W_, own, P, t):
        lab = self.teacher(W_, own, P, t); self.S.append(own.copy()); self.A.append(lab.copy())
        if self.cell is None: self.Pt.append(self.sched(t).copy()); return lab
        ac = self.cell(W_, own, P, t); self.Pt.append(self.sched(t).copy()); return lab if self.rng.random() < self.beta else ac


def bend():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); rng = np.random.default_rng(seed + 5500); net = Net(); opt = torch.optim.Adam(net.parameters(), lr=3e-3)
    SIZES = tuple(int(x) for x in E('SIZES', '8,12,16').split(',')); TRACK = int(E('TRACK', '1')); NOISE = float(E('PNOISE', '0.05'))
    name = f'tport_bend_{seed}{TAG}'; data = {n: [] for n in SIZES}; hist = []; t0 = time.time(); ITER, EPI, STEPS = int(E('ITER', '8')), int(E('EPI', '40')), int(E('STEPS', '300'))
    for it in range(ITER):
        beta = 1.0 if it == 0 else max(0.0, 0.5 - 0.1 * it)
        for n in SIZES:
            C.set_n(n)
            for p in C.touches(n, EPI, seed * 100_000 + it * 1000 + n + 7):
                sch, tea = plan_episode(n, p, rng, TRACK); R = Recorder(net if it else None, sch, tea, beta, rng, NOISE); F.episode(p, R)
                data[n].append((np.array(R.S, np.float32), np.array(R.Pt, np.float32), np.array(R.A, np.float32)))
        for k in range(STEPS):
            n = SIZES[k % len(SIZES)]; idx = rng.choice(len(data[n]), min(16, len(data[n])), replace=False)
            S = torch.tensor(np.stack([data[n][i][0] for i in idx])); Pt = torch.tensor(np.stack([data[n][i][1] for i in idx])); A = torch.tensor(np.stack([data[n][i][2] for i in idx]))
            Pt = Pt + NOISE * torch.randn_like(Pt)
            B, T = S.shape[:2]; up = down = torch.zeros(B, n, M); sl = torch.full((B, n, 1), tt.LENGTH / n / 0.2); loss = 0.0
            for t in range(T):
                a, up, down = net.step(S[:, t], Pt[:, t], sl, up, down); loss = loss + ((torch.cat([a[..., 0], a[..., 1]], 1) - A[:, t]) ** 2).mean()
            loss = loss / T; opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        ev = {}
        for n in SIZES:
            C.set_n(n); ps = C.touches(n, 40, 66_000 + n); ev[n] = float(np.mean([F.episode(p, PortCell(net, Schedule(n, spot(n, p))))['held'] for p in ps]))
        hist.append(dict(iter=it, loss=float(loss), held_true=ev, episodes=sum(len(v) for v in data.values()))); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
        torch.save(net.state_dict(), f'{HERE}/runs/{name}.pt')
    json.dump(dict(seed=seed, sizes=SIZES, track=TRACK, noise=NOISE, H=H, M=M, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/{name}.json', 'w'), indent=1)


# ---------------------------------------------------------------- boards
def _held(ps, mk):
    r = [F.episode(ps[i], mk(i)) for i in range(len(ps))]; h = np.array([q['held'] for q in r])
    return dict(held=float(h.mean()), launched=float(np.mean([q['launched'] for q in r])), _h=h.astype(int).tolist())


def _board(args):
    n, bseed = args; C.set_n(n); torch.set_num_threads(1); net = Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tport_bend_{bseed}{TAG}.pt'))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); rng = np.random.default_rng(4242 + n); out = {}
    late = int(0.4 / F.DTT); wrongs = []
    for p in ps:
        segs = [k for k in F.SEGS if k != p['seg']]; wrongs.append(spot(n, dict(seg=int(rng.choice(segs)), along=0.5, side=-p['side'])))
    out['port_true'] = _held(ps, lambda i: PortCell(net, Schedule(n, spot(n, ps[i]))))
    out['late_0.4s'] = _held(ps, lambda i: PortCell(net, Schedule(n, spot(n, ps[i]), on=late)))
    out['moved_0.4s'] = _held(ps, lambda i: PortCell(net, Schedule(n, spot(n, ps[i]), on=late, wrong=wrongs[i])))
    out['zero'] = _held(ps, lambda i: PortCell(net, Schedule(n, spot(n, None))))
    for g in (1, 2, 3):
        Q = sender_port(n, g, ps); out[f'school_{g}'] = _held(ps, lambda i: PortCell(net, Schedule(n, Q[i])))
    if bseed == 1:   # sender alone, read by the exact rule through a decoder (how good is the port itself?)
        for g in (1, 2, 3):
            Q = sender_port(n, g, ps); out[f'rule_decoded_{g}'] = _held(ps, lambda i: C.ScaleRule(dict(decode(Q[i]), along=0.5)))
    return f'n{n}_b{bseed}', out


def boards():
    from multiprocessing import Pool
    seeds = [int(s) for s in E('SEEDS', '1,2,3').split(',')]
    jobs = [(n, s) for n in [int(x) for x in E('APPLYN', '8,12,16,24').split(',')] for s in seeds]
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_board, jobs))
    for k, v in res.items(): print(k, json.dumps({a: round(b['held'], 3) for a, b in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tport_boards{TAG}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'heads': heads, 'bend': bend, 'boards': boards}[sys.argv[1]]()
