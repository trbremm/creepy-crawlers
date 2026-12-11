"""Drum-mode touch skin (owner 2026-12-08: "can we use any of our recent strategies, multiplication, eigen decomposition, etc. To scale
that to size?"). Follows tentskin.py (LOG 2026-12-08 14:44), whose learned skin failed at spacings it was not trained at: its learned
messages spread the touch over a number of hops, and a hop is a different length at each spacing, so it wrote false touches.

Here the spreading is done by the shape, not learned (the lesson of the seams, the twist join and the drum mode of the trees):
  local cell (trained)  each skin cell sees only its own 8 pressure points at the end of the press and says (q, side): how much of its
                        patch is pressed, q >= 0, and which side. No messages, no spacing input. f(0) is subtracted, so an untouched cell
                        says exactly 0: it cannot make a false touch.
  spread (by the shape) the skin chain's link matrix with links weighted by their real length (the metric Laplacian, weights 1/s^2,
                        reflecting ends) is eigen-decomposed, L = V diag(lam) V^T, and the source q * side * s is spread by its heat kernel
                        exp(t L) = V diag(exp(t lam)) V^T, t = W^2 / 2, which makes a 0.1 m wide spot in metres at any spacing. The total
                        pressed length M = sum q s (the weight on the constant eigenvector, lam = 0) normalises it, so the spot's height
                        does not depend on how hard or how wide the press is: field_x = sqrt(2 pi) W * spread / M, field_y = 0.
  port and muscles      as tentskin.py: each segment reads this field at its centre (interpolation), the port slice writes the clean ring;
                        the ES fine-tuned field-port bend cells, unchanged.
Trained at ONE spacing (2.5 cm) only; tested at 1.25 to 8 cm.
  SEED=1 python tentskin_drum.py train   -> runs/tskindrum_<s>.pt, results/feel/tskindrum_train_<s>.json
  python tentskin_drum.py quality        -> results/feel/tskindrum_quality.json
  python tentskin_drum.py boards         -> results/feel/tskindrum_boards.json
  python tentskin_drum.py boards16late   -> results/feel/tskindrum_boards16late.json (16 segments, port 0.4 s late)
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('PRESS', '2')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentskin as K   # imports tentfeel before tentacle (muscle settings)
import tentacle as tt
import torch, torch.nn as nn
E = os.environ.get
OUT = K.OUT; W = K.W; TT = W * W / 2
_KER = {}


def kernel(S):
    """heat kernel exp(t L) of the skin chain at spacing S, from the eigen decomposition of its metric Laplacian"""
    if S not in _KER:
        zc, *_ = K.cells(S); n = len(zc); s = tt.LENGTH / n; A = np.zeros((n, n))
        for j in range(n - 1): A[j, j + 1] = A[j + 1, j] = 1 / s ** 2
        L = A - np.diag(A.sum(1)); lam, V = np.linalg.eigh(L)
        _KER[S] = (torch.tensor(V @ np.diag(np.exp(TT * lam)) @ V.T, dtype=torch.float32), s, lam)
    return _KER[S]


class Local(nn.Module):
    def __init__(self):
        super().__init__(); self.f = nn.Sequential(nn.Linear(2 * K.KT, 16), nn.Tanh(), nn.Linear(16, 2))

    def qs(self, x):
        o = self.f(x) - self.f(torch.zeros_like(x[..., :1, :]))  # an untouched cell says exactly 0
        return o[..., 0].abs(), torch.tanh(4 * o[..., 1])

    def forward(self, skin, S):        # skin (B, T, nc, 2KT): only the last tick is used -> field (B, nc, 2)
        q, sd = self.qs(skin[:, -1])
        return self.field(q, sd, S)

    @staticmethod
    def field(q, sd, S):
        Kt, s, _ = kernel(S); src = q * s; M = src.sum(1, keepdim=True) + 1e-6
        fx = math.sqrt(2 * math.pi) * W * (src * sd) @ Kt.T / M / s
        return torch.stack([fx, torch.zeros_like(fx)], -1)


def train():
    seed = int(E('SEED', '1')); torch.manual_seed(seed); torch.set_num_threads(1); t0 = time.time(); S = 0.025
    X, Y, _ = K.make_set(S, int(E('NDATA', '1500')), 7000 * seed + 250); X = torch.from_numpy(X[:, -1:].astype(np.float32)); Y = torch.from_numpy(Y)
    net = Local(); opt = torch.optim.Adam(net.parameters(), lr=3e-3); steps = int(E('STEPS', '2000')); hist = []
    for it in range(steps):
        idx = torch.randint(0, len(X), (64,)); loss = ((net(X[idx], S) - Y[idx]) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
        if it % 200 == 0 or it == steps - 1: hist.append(dict(it=it, loss=float(loss))); print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
    torch.save(net.state_dict(), f'{HERE}/runs/tskindrum_{seed}.pt')
    json.dump(dict(seed=seed, hist=hist, seconds=round(time.time() - t0)), open(f'{OUT}/tskindrum_train_{seed}.json', 'w'), indent=1)


def load(seed):
    net = Local(); net.load_state_dict(torch.load(f'{HERE}/runs/tskindrum_{seed}.pt', weights_only=True)); net.eval(); return net


@torch.no_grad()
def fields(net, S, skins): return np.concatenate([net(torch.from_numpy(np.stack([x[-1:] for x in skins[i:i + 100]]).astype(np.float32)), S).numpy() for i in range(0, len(skins), 100)])


def _quality(args):
    g, S = args; torch.set_num_threads(1); net = load(g); X, Y, P = K.make_set(S, 300, 99_000 + int(S * 1e4)); Q = fields(net, S, list(X.astype(np.float32)))
    zc, *_ = K.cells(S); pk = np.abs(Q[..., 0]).argmax(1); side = np.sign(Q[np.arange(len(P)), pk, 0]); far = np.abs(Y[..., 0]) < 0.05
    return f's{g}_S{S}', dict(cells=len(zc), mse=float(((Q - Y) ** 2).mean()), within_5cm=float(np.mean([abs(zc[k] - p['zt']) <= 0.05 for k, p in zip(pk, P)])),
                              within_10cm=float(np.mean([abs(zc[k] - p['zt']) <= 0.1 for k, p in zip(pk, P)])), side_right=float(np.mean([s == p['side'] for s, p in zip(side, P)])),
                              peak=float(np.abs(Q[np.arange(len(P)), pk, 0]).mean()), phantom=float(np.abs(Q[..., 0][far]).mean()))


def quality():
    from multiprocessing import Pool
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_quality, [(g, S) for g in (1, 2, 3) for S in K.QS]))
    for k, v in res.items(): print(k, json.dumps({a: round(x, 3) for a, x in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tskindrum_quality.json', 'w'), indent=1)


def skin_fields(n, g, ps, S):
    rng = np.random.default_rng(g + 900); sl = tt.LENGTH / n; X = []
    for p in ps: X.append(K.episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], rng.uniform(0.004, 0.025), rng))
    return K.to_segments(fields(load(g), S, X), S, n)


def _board(args):
    n, b, conds = args
    import tentcomb as C, tentfeel as F, tentport as T, tentfield as TF
    C.set_n(n); torch.set_num_threads(1); net = TF.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}_es_2_best.pt', weights_only=True))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); late = int(0.4 / F.DTT); out = {}
    for c in conds:
        parts = c.split('_'); g = int(parts[0][4:]); S = float(parts[1][1:]); Q = skin_fields(n, g, ps, S); on = late if 'late' in parts else 0
        out[c] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=on)))
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    jobs = []
    for n in (8, 12, 16, 24):
        for b in (1, 2, 3):
            cs = [f'drum{g}_S{S}' for g in (1, 2, 3) for S in ((0.0125, 0.025, 0.05, 0.08) if n in (16, 24) else (0.025,))]
            if n == 24: cs += [f'drum{g}_S0.025_late' for g in (1, 2, 3)]
            for i in range(0, len(cs), 3): jobs.append((n, b, cs[i:i + 3]))
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tskindrum_boards.json', 'w'), indent=1)


def boards16late():
    """The hanging grab of the tentacle page's feel-then-grab game (16 segments) with the port switched on 0.4 s late, which the
    boards above ran only on 24: drum skins 1-3 at 1.25 / 2.5 / 5 cm, field bend cells 1-3. -> results/feel/tskindrum_boards16late.json"""
    from multiprocessing import Pool
    jobs = [(16, b, [f'drum{g}_S{S}_late' for g in (1, 2, 3)]) for b in (1, 2, 3) for S in (0.0125, 0.025, 0.05)]
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tskindrum_boards16late.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'train': train, 'quality': quality, 'boards': boards, 'boards16late': boards16late}[sys.argv[1]]()
