"""Train small, combine, apply big (owner 2026-12-06: "I would still prefer to do the method of train small, combine and apply big"),
for grabbing by feel (tentfeel.py).
Schools, each a small shared segment cell or an existing one, trained on the 8- and 12-segment arms only:
  feel    the touch school (tenttouch.py, double press), unchanged: where along the arm (m), side, shape, size
  bend    a fresh shared cell (H=16) learns the scale-free exact local rule by copying it (behaviour cloning with DAgger, by gradient
          through the cells' messages): a joint that lies within REACH (0.4 m) below the touched segment curls towards the touched side
          by KAPPA (8 rad/m) x its segment length, capped at the joint limit, and every joint holds its angle against gravity (the
          rule's gravity compensation reads MuJoCo's load torque; the cell has only its own senses and its neighbours' messages).
          Its feel sockets: where the touch ends relative to this joint (m / REACH), side, own segment length (/ 0.2 m).
Combine: the feel school's guess goes into the bend cell's feel sockets. Nothing is trained together.
Apply big: the same cell, unchanged, on 16 and 24 segments (never trained there); the touch school trained on 16 segments is used
on 24 too (its skin points are then 0.83 cm apart, never seen).
  python tentcomb.py rule                   the scale-free rule on 8 / 12 / 16 / 24 segments, true touch -> results/feel/comb_rule.json
  SEED=1 python tentcomb.py bend            the bend school -> runs/tcomb_bend_<s>.pt, results/feel/tcomb_bend_<s>.json
  python tentcomb.py apply                  every bend seed on 8 / 12 / 16 / 24 segments with true / guess / none -> results/feel/comb_apply.json
"""
import os, sys, json, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import tentfeel as F
import tentacle as tt
import tenttouch as tc
E = os.environ.get
KAPPA, REACH = 8.0, 0.4
OUT = F.OUT


def set_n(n):
    F.N = n; F.SL = tt.LENGTH / n; F.SEGS = tuple(k for k in range(n) if 0.2 - 1e-9 <= k * F.SL < 1.2 - 1e-9)


def zend(I): return (I['seg'] + 1) * F.SL   # depth of the bottom of the touched segment


class ScaleRule:
    """the exact local rule in metres: joint k (at depth k SL) curls by -side * min(JMAX, KAPPA SL) if 0 <= k SL - z_end < REACH"""
    def __init__(self, info): self.info, self.q = info, None

    def __call__(self, W, own, P, t):
        if self.q is None:
            I = self.info(W) if callable(self.info) else self.info; d = np.arange(F.N) * F.SL - zend(I)
            self.q = np.where((d > -1e-9) & (d < REACH - 1e-9), -I['side'] * min(tt.JMAX, KAPPA * F.SL), 0.0)
        return F.acts_for(self.q, W)


def touches(n, count, seed):
    set_n(n); rng = np.random.default_rng(seed); out = []
    for _ in range(count):
        p = tc.sample(rng, n, F.SEGS); out.append(dict(shape=tc.SHAPES.index(p['shape']), size=p['size'], rot=p['rot'], seg=p['seg'], along=p['along'], side=p['side']))
    return out


def rule():
    res = {}
    for n in (8, 12, 16, 24):
        ps = touches(n, 300, 55_000 + n); r = [F.episode(p, ScaleRule(p)) for p in ps]; h = np.array([q['held'] for q in r]); sh = np.array([p['shape'] for p in ps])
        res[n] = dict(held=float(h.mean()), by_shape=[float(h[sh == c].mean()) for c in range(3)], launched=float(np.mean([q['launched'] for q in r])))
        print(n, json.dumps(res[n]), flush=True)
    json.dump(res, open(f'{OUT}/comb_rule.json', 'w'), indent=1)


# ---------------------------------------------------------------- the bend cell
import torch, torch.nn as nn
H, M, NFB = 16, 3, 3
NI = 6 + 2 * M + NFB + 1; NO = 2 + 2 * M


def feel_b(I):
    if I is None: return np.zeros((F.N, NFB))
    X = np.zeros((F.N, NFB)); X[:, 0] = (np.arange(F.N) * F.SL - zend(I)) / REACH; X[:, 1] = I['side']; X[:, 2] = F.SL / 0.2; return X


class Net(nn.Module):
    def __init__(self):
        super().__init__(); self.l1 = nn.Linear(NI, H); self.l2 = nn.Linear(H, NO)

    def step(self, own, fb, up, down):         # own (B, n, 6), fb (B, n, 3), up / down (B, n, M): last tick's messages
        z = own.new_zeros(own.shape[0], 1, M); above = torch.cat([z, down[:, :-1]], 1); below = torch.cat([up[:, 1:], z], 1)
        X = torch.cat([own, above, below, fb, torch.ones_like(own[..., :1])], 2); o = torch.tanh(self.l2(torch.tanh(self.l1(X))))
        return (o[..., :2] + 1) / 2, o[..., 2:2 + M], o[..., 2 + M:]


class BendCell:
    def __init__(self, net, I): self.net, self.fb = net, torch.tensor(feel_b(I), dtype=torch.float32)[None]; self.up = self.down = torch.zeros(1, F.N, M)

    def __call__(self, W, own, P, t):
        with torch.no_grad(): a, self.up, self.down = self.net.step(torch.tensor(own, dtype=torch.float32)[None], self.fb, self.up, self.down)
        a = a[0].numpy(); return np.concatenate([a[:, 0], a[:, 1]])


class Recorder:
    """drives with the cell (or the rule) and records the senses and the rule's action in every visited state (DAgger)"""
    def __init__(self, I, net, beta, rng):
        self.rule, self.I, self.beta, self.rng = ScaleRule(I), I, beta, rng; self.cell = BendCell(net, I) if net is not None else None; self.S, self.A = [], []

    def __call__(self, W, own, P, t):
        lab = self.rule(W, own, P, t); self.S.append(own.copy()); self.A.append(lab.copy())
        if self.cell is None: return lab
        ac = self.cell(W, own, P, t); return lab if self.rng.random() < self.beta else ac


def bend():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); rng = np.random.default_rng(seed + 4400); net = Net(); opt = torch.optim.Adam(net.parameters(), lr=3e-3)
    SIZES = tuple(int(x) for x in E('SIZES', '8,12').split(','))
    name = f'tcomb_bend_{seed}{E("TAG", "")}'; data = {n: [] for n in SIZES}; hist = []; t0 = time.time(); ITER, EPI, STEPS = int(E('ITER', '8')), int(E('EPI', '40')), int(E('STEPS', '300'))
    for it in range(ITER):
        beta = 1.0 if it == 0 else max(0.0, 0.5 - 0.1 * it)
        for n in SIZES:
            for p in touches(n, EPI, seed * 100_000 + it * 1000 + n):
                R = Recorder(p, net if it else None, beta, rng); F.episode(p, R); data[n].append((np.array(R.S, np.float32), feel_b(p).astype(np.float32), np.array(R.A, np.float32)))
        for k in range(STEPS):
            n = SIZES[k % len(SIZES)]; idx = rng.choice(len(data[n]), min(16, len(data[n])), replace=False)
            S = torch.tensor(np.stack([data[n][i][0] for i in idx])); FB = torch.tensor(np.stack([data[n][i][1] for i in idx])); A = torch.tensor(np.stack([data[n][i][2] for i in idx]))
            B, T = S.shape[:2]; up = down = torch.zeros(B, n, M); loss = 0.0
            for t in range(T):
                a, up, down = net.step(S[:, t], FB, up, down); loss = loss + ((torch.cat([a[..., 0], a[..., 1]], 1) - A[:, t]) ** 2).mean()
            loss = loss / T; opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        ev = {}
        for n in SIZES:
            ps = touches(n, 40, 66_000 + n); ev[n] = float(np.mean([F.episode(p, BendCell(net, p))['held'] for p in ps]))
        hist.append(dict(iter=it, loss=float(loss), held_true=ev, episodes=sum(len(v) for v in data.values()))); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
        torch.save(net.state_dict(), f'{HERE}/runs/{name}.pt')
    json.dump(dict(seed=seed, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/{name}.json', 'w'), indent=1)


# ---------------------------------------------------------------- apply big
def guesses16(n, ps, gseed):
    """the touch school trained on 16 segments, run on these touches' skin on an n-segment arm (n = 16 or 24; 8 / 12 use their own)"""
    import torch as T_; S = []
    rng = np.random.default_rng(gseed + 900)
    for p in ps:
        sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); S.append(sk.astype(np.float32))
    net = tc.Brain(); net.load_state_dict(T_.load(f'{HERE}/runs/ttouch2{"_n16" if n != 8 else ""}_shared_{gseed}.pt')); net.eval(); G = []
    with T_.no_grad():
        for i in range(0, len(S), 100):
            w, att, what, img = net(T_.from_numpy(np.stack(S[i:i + 100]))); ps_ = w[..., 0].argmax(1); ar = T_.arange(len(ps_))
            G += [dict(seg=int(a), side=1 if float(b) > 0 else -1, along=0.5, size=0.09, pshape=np.full(3, 1 / 3)) for a, b in zip(ps_, w[ar, ps_, 2])]
    return G


def _apply(args):
    n, seed = args; set_n(n); torch.set_num_threads(1); net = Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tcomb_bend_{seed}{E("TAG", "")}.pt')); ps = touches(n, 300, 77_700 + n)
    G = guesses16(n, ps, seed); out = {}
    for arm, mk in (('true', lambda i: BendCell(net, ps[i])), ('guess', lambda i: BendCell(net, G[i])), ('none', lambda i: BendCell(net, None)),
                    ('rule_true', lambda i: ScaleRule(ps[i])), ('rule_guess', lambda i: ScaleRule(G[i]))):
        if arm.startswith('rule') and seed != 1: continue
        r = [F.episode(ps[i], mk(i)) for i in range(len(ps))]; h = np.array([q['held'] for q in r]); sh = np.array([p['shape'] for p in ps])
        out[arm] = dict(held=float(h.mean()), by_shape=[float(h[sh == c].mean()) for c in range(3)], launched=float(np.mean([q['launched'] for q in r])))
    out['guess_side_right'] = float(np.mean([g['side'] == p['side'] for g, p in zip(G, ps)])); out['guess_seg_right'] = float(np.mean([g['seg'] == p['seg'] for g, p in zip(G, ps)]))
    return f'n{n}_s{seed}', out


def apply():
    from multiprocessing import Pool
    seeds = [int(s) for s in E('SEEDS', '1,2,3').split(',')]
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_apply, [(n, s) for n in [int(x) for x in E('APPLYN', '8,12,16,24').split(',')] for s in seeds]))
    for k, v in res.items(): print(k, json.dumps(v), flush=True)
    json.dump(res, open(f'{OUT}/comb_apply{E("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'rule': rule, 'bend': bend, 'apply': apply}[sys.argv[1]]()
