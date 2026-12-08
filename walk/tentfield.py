"""The tentacle on the field port (owner 2026-12-08: "Port the tentacle to use the new handwritten port"; the field port of
ribbon/fieldport.py, PR 28: a port language set by geometry, not learned).

Per segment, the port is a RING of K = 16 points at fixed, even angles. A ring's FIELD is its dipole m = (2/K) sum_k a_k (cos th_k, sin th_k):
where on the ring the activity sits, read from the points' places with no trained read-out.
  sender (touch part): the frozen touch school; each segment's cell drives a ring of 16 points of its own (activities a = tanh(W h + b),
          angles th learned, starting even). Its field is computed from those places. Trained so that the field says (side x spot, 0):
          the arrow points to the touched side, its length is the smooth spot of tentport.py (0.1 m wide, in metres). That is the
          "dip" code of fieldport.py.
  port slice (hand-written, not trained): reads the sender's field and writes it back as a clean ring, p_k = m_x cos th_k + m_y sin th_k.
  receiver (bend part): a fresh bend cell that reads only its own segment's 16 port-ring values (plus its senses, messages and segment
          length), copying the scale-free rule by DAgger as tentport.py (same tracking plan, port noise 0.05 on the ring).
Nothing learned is shared: the sender's ring and the receiver's input weights meet only at the clean ring.
  python tentfield.py heads              -> runs/tfield_head{,_n16}_<s>.pt, results/feel/tfield_heads.json
  SEED=1 python tentfield.py bend        -> runs/tfield_bend_<s>.pt, results/feel/tfield_bend_<s>.json
  python tentfield.py boards             -> results/feel/tfield_boards.json
  python tentfield.py turned             -> results/feel/tfield_turned.json  (a sender whose ring is turned by 180 deg: a different "dialect")
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentport as T, tentcomb as C, tentfeel as F, tentacle as tt, tenttouch as tc
import torch, torch.nn as nn
E = os.environ.get
OUT = T.OUT; K = 16; TH = 2 * math.pi * np.arange(K) / K; CS = np.stack([np.cos(TH), np.sin(TH)], 1).astype(np.float32)   # (K, 2)


def ring_of(m):
    """the port slice: a field (..., 2) written back as a clean ring (..., K)"""
    return (m @ CS.T).astype(np.float32)


def field_spot(n, I):
    """designed field per segment (n, 2): (side x spot, 0)"""
    s = T.spot(n, I); return np.stack([s[:, 1], np.zeros(n, np.float32)], 1)


class RingHead(nn.Module):
    def __init__(self):
        super().__init__(); self.f = nn.Sequential(nn.Linear(tc.HID, 16), nn.Tanh(), nn.Linear(16, K), nn.Tanh()); self.th = nn.Parameter(torch.tensor(TH, dtype=torch.float32))

    def forward(self, h, turn=0.0):
        a = self.f(h); th = self.th + turn; return (2.0 / K) * torch.stack([(a * torch.cos(th)).sum(-1), (a * torch.sin(th)).sum(-1)], -1)


def heads():
    torch.set_num_threads(int(E('THREADS', '4'))); res = {}; t0 = time.time(); plan = {'': (8,), '_n16': (12, 16)}
    data = {n: T.skins(n, int(E('NHEAD', '3000')), 91_000 + n) for n in (8, 12, 16)}; test = {n: T.skins(n, 500, 92_000 + n) for n in (8, 12, 16, 24)}
    print('skins made', f'{time.time() - t0:.0f}s', flush=True)
    for suf, ns in plan.items():
        for g in (1, 2, 3):
            torch.manual_seed(g); net = T.school(8 if suf == '' else 16, g); hd = RingHead(); opt = torch.optim.Adam(hd.parameters(), lr=3e-3)
            Hs = {n: T.cell_states(net, torch.from_numpy(data[n][0])) for n in ns}; Ys = {n: torch.from_numpy(np.stack([field_spot(n, p) for p in data[n][1]])) for n in ns}
            for it in range(int(E('HSTEPS', '3000'))):
                n = ns[it % len(ns)]; idx = torch.randint(0, len(Hs[n]), (128,)); loss = ((hd(Hs[n][idx]) - Ys[n][idx]) ** 2).mean()
                opt.zero_grad(); loss.backward(); opt.step()
            torch.save(hd.state_dict(), f'{HERE}/runs/tfield_head{suf}_{g}.pt'); r = {}
            for n in ((8,) if suf == '' else (12, 16, 24)):
                S, P = test[n]; Y = np.stack([field_spot(n, p) for p in P])
                with torch.no_grad(): Q = hd(T.cell_states(net, torch.from_numpy(S))).numpy()
                sl = tt.LENGTH / n; pk = np.abs(Q[..., 0]).argmax(1); side = np.sign(Q[np.arange(len(P)), pk, 0])
                r[n] = dict(mse=float(((Q - Y) ** 2).mean()), within_10cm=float(np.mean([abs((k + 0.5) * sl - (p['seg'] + p['along']) * sl) <= 0.1 for k, p in zip(pk, P)])),
                            side_right=float(np.mean([s_ == p['side'] for s_, p in zip(side, P)])), peak=float(np.abs(Q[np.arange(len(P)), pk, 0]).mean()),
                            angle_drift_deg=float((hd.th.detach().numpy() - TH).std() * 180 / math.pi))
                print(f'ring head{suf} seed {g} n {n}', json.dumps(r[n]), flush=True)
            res[f'head{suf}_{g}'] = r
    json.dump(res, open(f'{OUT}/tfield_heads.json', 'w'), indent=1)


def sender_field(n, gseed, ps, turn=0.0):
    rng = np.random.default_rng(gseed + 900); S = []
    for p in ps:
        sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); S.append(sk.astype(np.float32))
    net = T.school(n, gseed); hd = RingHead(); hd.load_state_dict(torch.load(f'{HERE}/runs/tfield_head{"_n16" if n != 8 else ""}_{gseed}.pt'))
    with torch.no_grad(): return np.concatenate([hd(T.cell_states(net, torch.from_numpy(np.stack(S[i:i + 100]))), turn).numpy() for i in range(0, len(S), 100)])


# ---------------------------------------------------------------- receiver
H, M = T.H, T.M
NI = 6 + 2 * M + K + 1 + 1; NO = 2 + 2 * M


class Net(nn.Module):
    def __init__(self):
        super().__init__(); self.l1 = nn.Linear(NI, H); self.l2 = nn.Linear(H, NO)

    def step(self, own, port, sl, up, down):
        z = own.new_zeros(own.shape[0], 1, M); above = torch.cat([z, down[:, :-1]], 1); below = torch.cat([up[:, 1:], z], 1)
        X = torch.cat([own, above, below, port, sl, torch.ones_like(own[..., :1])], 2); o = torch.tanh(self.l2(torch.tanh(self.l1(X))))
        return (o[..., :2] + 1) / 2, o[..., 2:2 + M], o[..., 2 + M:]


class RingCell:
    """reads the clean ring written by the port slice from a field schedule (sched(t) -> (n, 2) field)"""
    def __init__(self, net, sched, noise=0.0, rng=None):
        self.net, self.sched, self.noise, self.rng = net, sched, noise, rng; self.up = self.down = torch.zeros(1, F.N, M); self.sl = torch.full((1, F.N, 1), F.SL / 0.2)

    def __call__(self, W_, own, P, t):
        r = ring_of(self.sched(t))
        if self.noise: r = r + self.noise * self.rng.standard_normal(r.shape).astype(np.float32)
        with torch.no_grad(): a, self.up, self.down = self.net.step(torch.tensor(own, dtype=torch.float32)[None], torch.tensor(r)[None], self.sl, self.up, self.down)
        a = a[0].numpy(); return np.concatenate([a[:, 0], a[:, 1]])


def plan_episode(n, p, rng):
    sch, tea = T.plan_episode(n, p, rng, True)   # spot schedule + teacher; convert the spots to fields
    fs = T.Schedule(n, field_spot(n, p), sch.on, None if sch.wrong is None else np.stack([sch.wrong[:, 1], 0 * sch.wrong[:, 1]], 1)); return fs, tea


class Recorder:
    def __init__(self, net, sched, teacher, beta, rng, noise):
        self.sched, self.teacher, self.beta, self.rng = sched, teacher, beta, rng; self.cell = RingCell(net, sched, noise, rng) if net is not None else None; self.S, self.Pt, self.A = [], [], []

    def __call__(self, W_, own, P, t):
        lab = self.teacher(W_, own, P, t); self.S.append(own.copy()); self.A.append(lab.copy()); self.Pt.append(ring_of(self.sched(t)))
        if self.cell is None: return lab
        ac = self.cell(W_, own, P, t); return lab if self.rng.random() < self.beta else ac


def bend():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); rng = np.random.default_rng(seed + 6600); net = Net(); opt = torch.optim.Adam(net.parameters(), lr=3e-3)
    SIZES = (8, 12, 16); NOISE = 0.05; data = {n: [] for n in SIZES}; hist = []; t0 = time.time(); ITER, EPI, STEPS = int(E('ITER', '8')), int(E('EPI', '40')), int(E('STEPS', '300'))
    for it in range(ITER):
        beta = 1.0 if it == 0 else max(0.0, 0.5 - 0.1 * it)
        for n in SIZES:
            C.set_n(n)
            for p in C.touches(n, EPI, seed * 100_000 + it * 1000 + n + 7):
                sch, tea = plan_episode(n, p, rng); R = Recorder(net if it else None, sch, tea, beta, rng, NOISE); F.episode(p, R)
                data[n].append((np.array(R.S, np.float32), np.array(R.Pt, np.float32), np.array(R.A, np.float32)))
        for k in range(STEPS):
            n = SIZES[k % len(SIZES)]; idx = rng.choice(len(data[n]), min(16, len(data[n])), replace=False)
            S = torch.tensor(np.stack([data[n][i][0] for i in idx])); Pt = torch.tensor(np.stack([data[n][i][1] for i in idx])); A = torch.tensor(np.stack([data[n][i][2] for i in idx]))
            Pt = Pt + NOISE * torch.randn_like(Pt); B, Tn = S.shape[:2]; up = down = torch.zeros(B, n, M); sl = torch.full((B, n, 1), tt.LENGTH / n / 0.2); loss = 0.0
            for t in range(Tn):
                a, up, down = net.step(S[:, t], Pt[:, t], sl, up, down); loss = loss + ((torch.cat([a[..., 0], a[..., 1]], 1) - A[:, t]) ** 2).mean()
            loss = loss / Tn; opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        ev = {}
        for n in SIZES:
            C.set_n(n); ps = C.touches(n, 40, 66_000 + n); ev[n] = float(np.mean([F.episode(p, RingCell(net, T.Schedule(n, field_spot(n, p))))['held'] for p in ps]))
        hist.append(dict(iter=it, loss=float(loss.detach()), held_true=ev)); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
        torch.save(net.state_dict(), f'{HERE}/runs/tfield_bend_{seed}.pt')
    json.dump(dict(seed=seed, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/tfield_bend_{seed}.json', 'w'), indent=1)


# ---------------------------------------------------------------- boards
def _board(args):
    n, b = args; C.set_n(n); torch.set_num_threads(1); net = Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}.pt'))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); late = int(0.4 / F.DTT); out = {}
    out['field_true'] = T._held(ps, lambda i: RingCell(net, T.Schedule(n, field_spot(n, ps[i]))))
    out['zero'] = T._held(ps, lambda i: RingCell(net, T.Schedule(n, np.zeros((n, 2), np.float32))))
    for g in (1, 2, 3):
        Q = sender_field(n, g, ps)
        out[f'school_{g}'] = T._held(ps, lambda i: RingCell(net, T.Schedule(n, Q[i])))
        out[f'school_{g}_late'] = T._held(ps, lambda i: RingCell(net, T.Schedule(n, Q[i], on=late)))
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_board, [(n, b) for n in (8, 12, 16, 24) for b in (1, 2, 3)]))
    for k, v in res.items(): print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tfield_boards.json', 'w'), indent=1)


def _turned(args):
    n, b, turn = args; C.set_n(n); torch.set_num_threads(1); net = Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}.pt'))
    ps = C.touches(n, 300, 77_700 + n); Q = sender_field(n, 1, ps, turn); late = int(0.4 / F.DTT)
    return f'n{n}_b{b}_turn{round(turn * 180 / math.pi)}', T._held(ps, lambda i: RingCell(net, T.Schedule(n, Q[i], on=late)))


def turned():
    from multiprocessing import Pool
    with Pool(4) as pool: res = dict(pool.map(_turned, [(16, b, t) for b in (1, 2, 3) for t in (math.pi / 2, math.pi)]))
    for k, v in res.items(): print(k, round(v['held'], 3), flush=True)
    json.dump(res, open(f'{OUT}/tfield_turned.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'heads': heads, 'bend': bend, 'boards': boards, 'turned': turned}[sys.argv[1]]()
