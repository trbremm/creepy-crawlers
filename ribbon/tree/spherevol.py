"""A volume shaped like a sphere (owner, 2026-12-07 17:15: "sphere").
WHY A SPHERE, WHICH PROBLEM: a sphere's own pattern is that it focuses. A wave started anywhere spreads out, and the same wave closes in again on one
place: the point opposite (the antipode). No other place is special, and there are no edges. TASK 'anti': light one spot for a moment; after the
volume settles, only the spot opposite it must be on (and stay on). Nothing in the wiring says where 'opposite' is: every point runs the same rule,
and the rule only sees distances to its neighbours.
CONTROL (GEO=flat): a flat disc with the same area and point spacing, task 'the spot mirrored through the centre'. Nothing in a flat disc
focuses there, so this is expected to fail; it shows the shape, not the training, does the work.
VOLUME (no wires): points spread evenly (Fibonacci lattice) at spacing ~0.5; each point holds C numbers. Point j sends to point i
sum_b w_b(d_ij) M_b h_j, with 4 distance bands (centres 0, .4, .8, 1.2; width .3; cut at 1.6) and d measured ALONG the surface.
h <- (1-a) h + a tanh(A h + sum + bias + source*gin), the source is driven only for the first 2 steps. Answer per point = ro . h + c.
TRAIN on radii 2 and 2.5 (mixed per batch). Two answers: the FLASH (the strongest each point has been since step 4: only the opposite spot may
flash) and HELD (the answer at S and S+12 steps, so it must be a resting state). The first FLASH steps train the flash only (scoring the held answer
from the start stalled at loss 0.693), then both. A learned gate (as add.py) lets points hold. TEST on radii
2, 3, 4, 6 (232 to 2,090 points). Growing a sphere makes it flatter, so its neighbourhoods change: this is the test of whether that matters.
   GEO=<sphere|flat> SEED=1 python spherevol.py  -> results/sphere_<geo>_s<seed>.json, runs/...pt"""
import os, sys, json, time, math, warnings; warnings.filterwarnings('ignore')
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(1); torch.set_default_dtype(torch.float64)
E = lambda k, d: type(d)(os.environ.get(k, d))
GEO, SEED, C, STEPS, GATE, FLASH = E('GEO', 'sphere'), E('SEED', 1), E('C', 6), E('STEPS', 1500), E('GATE', 1), E('FLASH', 600); BUMP = E('BUMP', 1)
SPACING, REACH, BW, A_UPD, NOISE, BATCH, LR, HIT = 0.5, 1.6, 0.3, 0.5, 0.03, 16, 0.003, 0.6
CEN = torch.tensor([0.0, 0.4, 0.8, 1.2]); TASK = os.environ.get('TASK', 'anti'); NAME = f'sphere_{GEO}_s{SEED}' + ('' if C == 6 else f'_C{C}') + ('' if TASK == 'anti' else f'_{TASK}')
TRAIN_R, TEST_R = (2.0, 2.5), ((2.0, 3.0, 4.0, 6.0) if TASK == 'anti' else (2.0, 2.5, 3.0))   # meet: the owner (19:23) no longer minds large sizes; test at the trained radii (+3 for information)
BAND = 0.35   # meet: a point is on the meeting circle when its distances to the two spots differ by less than this


def settle(R): return int(round(8 * R + 10))          # steps given to a sphere of radius R (a wave must travel pi*R)


class Shape:
    def __init__(self, R, *, geometry=None):
        geometry = GEO if geometry is None else geometry
        self.R = R; area = 4 * math.pi * R * R; n = int(round(area / (SPACING ** 2 * math.sqrt(3) / 2)))
        if geometry == 'sphere':
            k = np.arange(n) + 0.5; z = 1 - 2 * k / n; th = math.pi * (1 + 5 ** 0.5) * k; r = np.sqrt(1 - z * z)
            X = np.stack([r * np.cos(th), r * np.sin(th), z], 1); D = R * np.arccos(np.clip(X @ X.T, -1, 1))    # distance along the surface
            self.opp = np.argmin(X @ X.T, 1)                                                                     # the point opposite each point
            T = D[self.opp]                                                                                      # distance of every point to i's antipode
        else:
            rd = 2 * R; k = np.arange(n) + 0.5; rr = rd * np.sqrt(k / n); th = math.pi * (1 + 5 ** 0.5) * k  # disc of the same area
            X = np.stack([rr * np.cos(th), rr * np.sin(th)], 1); D = np.linalg.norm(X[:, None] - X[None], axis=-1)
            M = np.linalg.norm(-X[:, None] - X[None], axis=-1); self.opp = np.argmin(M, 1); T = M                  # mirrored through the centre
        self.n = n; self.T = torch.tensor(T); self.D = torch.tensor(D)                                                                     # T[i, j] = distance of j from i's target
        I, J = np.nonzero((D < REACH) & ~np.eye(n, dtype=bool)); self.I, self.J = torch.tensor(I), torch.tensor(J); d = torch.tensor(D[I, J]); self.d = d
        win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2; w = win[:, None] * torch.exp(-((d[:, None] - CEN) / BW) ** 2)   # (pairs, 4)
        k = torch.exp(-d ** 2 / 0.5); self.K = torch.sparse_coo_tensor(torch.stack([self.I, self.J]), k, (n, n)).coalesce(); self.deg = torch.zeros(n).index_add_(0, self.I, k)
        self.W = [torch.sparse_coo_tensor(torch.stack([self.I, self.J]), w[:, b], (n, n)).coalesce().to_sparse_csr() for b in range(4)]   # one sparse matrix per band


class Vol(torch.nn.Module):
    def __init__(self, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); r = lambda *s, sc=0.3: torch.nn.Parameter(sc * torch.randn(*s, generator=g))
        # M at 1.0/sqrt(C): 0.3 was too weak, the pulse died out and training stalled at loss 0.693. G, bg: learned gate (as add.py GATE=1), lets a point hold its state
        self.M = r(4, C, C, sc=1.0 / math.sqrt(C)); self.A = r(C, C, sc=0.3 / math.sqrt(C)); self.bias = r(C, sc=0.1); self.gin = r(C, sc=1.0)
        self.G = r(C, C, sc=0.3 / math.sqrt(C)); self.bg = torch.nn.Parameter(torch.full((C,), 1.0)); self.ro = r(C, sc=0.5); self.c = torch.nn.Parameter(torch.tensor([-2.0]))

    def run(self, sh, src, steps, noise=0.0, *, pulse_at=1, pulse=True):
        Bn = len(src); h = torch.zeros(Bn, sh.n, C); x = bump(sh, src) if BUMP or src.dim() == 2 else torch.zeros(Bn, sh.n).index_put_((torch.arange(Bn), src), torch.tensor(1.0)); outs = {}
        for st in range(1, max(steps) + 1):
            hf = h.permute(1, 0, 2).reshape(sh.n, Bn * C)
            msg = sum((Wb @ hf).reshape(sh.n, Bn, C).permute(1, 0, 2) @ self.M[b].T for b, Wb in enumerate(sh.W))
            drive = self.bias + (x[:, :, None] * self.gin if pulse and pulse_at <= st < pulse_at + 2 else 0.0)
            g = A_UPD * torch.sigmoid(h @ self.G.T + self.bg) if GATE else A_UPD
            h = (1 - g) * h + g * torch.tanh(h @ self.A.T + msg + drive)
            if noise: h = h + noise * torch.randn_like(h)
            o = h @ self.ro + self.c
            if st >= 4: peak = o if st == 4 else torch.maximum(peak, o)        # the strongest each point has been so far (the 'flash')
            if st in steps: outs[st] = o
        self.peak = peak
        return [outs[s] for s in steps]


def draw(sh, B, rng):
    """anti: one spot per example, (B,). meet: two spots at least 2 apart, (B, 2)"""
    if TASK == 'anti': return torch.tensor(rng.integers(0, sh.n, B))
    out = []
    while len(out) < B:
        a, b = rng.integers(0, sh.n, 2)
        if sh.D[a, b] >= 2.0: out.append((a, b))
    return torch.tensor(out)


def bump(sh, src):
    if src.dim() == 2: return torch.clamp(bump(sh, src[:, 0]) + bump(sh, src[:, 1]), max=1.0)
    """the input: a smooth spot of width ~1 round the source (a one-point kick is mostly short waves, which a grid slows down and keeps near the source)"""
    u = torch.zeros(sh.n, len(src)); u[src, torch.arange(len(src))] = 1.0
    for _ in range(4): u = (torch.sparse.mm(sh.K, u) + u) / (sh.deg[:, None] + 1)
    return (u / u.max(0).values).T


def target(sh, src):
    if src.dim() == 2: return ((sh.D[src[:, 0]] - sh.D[src[:, 1]]).abs() < BAND).double()   # (B, n): 1 on the circle (line, on the disc) halfway between the two spots
    return (sh.T[src] < HIT).double()   # (B, n): 1 near the point opposite the source


def loss_fn(l, y): return 0.5 * (torch.nn.functional.binary_cross_entropy_with_logits(l, y, reduction='none') * y).sum() / y.sum() + \
                          0.5 * (torch.nn.functional.binary_cross_entropy_with_logits(l, y, reduction='none') * (1 - y)).sum() / (1 - y).sum()


@torch.no_grad()
def score(sh, src, l):
    if src.dim() == 2:    # meet: recall = share of the circle that is on; precision = share of the on points that lie on the circle; ok = both >= 0.8
        y = target(sh, src) > 0; on = l > 0; tp = (on & y).sum(1).double(); rec = tp / y.sum(1).clamp(min=1); pre = tp / on.sum(1).clamp(min=1)
        return rec >= 0.8, pre >= 0.8, (rec >= 0.8) & (pre >= 0.8)
    return score_anti(sh, src, l)


def score_anti(sh, src, l):
    """hit: the strongest point is within HIT of the target; clean: nothing beyond 2*HIT of the target is on; ok: both"""
    T = sh.T[src]; best = l.argmax(1); hit = T[torch.arange(len(src)), best] < HIT; clean = ~((l > 0) & (T >= 2 * HIT)).any(1); on = ((l > 0) & (T < HIT)).any(1)
    return hit, clean & on, hit & clean & on


@torch.no_grad()
def evaluate(net, rng, B=60):
    res = {}
    for R in TEST_R:
        sh = Shape(R); src = draw(sh, B, rng); S = settle(R); l1, l2, l3 = net.run(sh, src, [S, S + 12, 2 * S])
        out = {}
        for nm, l in (('S', l1), ('S+12', l2)):
            h, c, ok = score(sh, src, l); out[nm] = dict(hit=float(h.double().mean()), clean_on=float(c.double().mean()), ok=float(ok.double().mean()))
        h, c, ok = score(sh, src, l3); out['2S'] = dict(hit=float(h.double().mean()), clean_on=float(c.double().mean()), ok=float(ok.double().mean()))
        h, c, ok = score(sh, src, net.peak); out['flash'] = dict(hit=float(h.double().mean()), clean_on=float(c.double().mean()), ok=float(ok.double().mean()))
        out['n'] = sh.n; out['steps'] = S; res[str(R)] = out
    return res


if __name__ == '__main__':
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100); net = Vol(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR)
    shapes = [Shape(R) for R in TRAIN_R]; hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        sh = shapes[step % 2]; src = draw(sh, BATCH, rng); S = settle(sh.R) + int(rng.integers(-4, 5)); y = target(sh, src)
        l1, l2 = net.run(sh, src, [S, S + 12], noise=NOISE); loss = loss_fn(net.peak, y) if step <= FLASH else (loss_fn(net.peak, y) + loss_fn(l1, y) + loss_fn(l2, y)) / 3
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            ok = float(score(sh, src, l2)[2].double().mean()); fl = float(score(sh, src, net.peak)[2].double().mean()); hist.append(dict(step=step, loss=loss.item(), ok=ok, flash=fl)); print(f'{NAME} step {step} R{sh.R} loss {loss.item():.4f} flash ok {fl:.2f} held ok {ok:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net, np.random.default_rng(999))
    for R, r in ev.items(): print(f'{NAME} test R{R} ({r["n"]} points, {r["steps"]} steps): flash ok {r["flash"]["ok"]:.2f} hit {r["flash"]["hit"]:.2f} | held ok at S {r["S"]["ok"]:.2f} S+12 {r["S+12"]["ok"]:.2f} 2S {r["2S"]["ok"]:.2f} | hit {r["S+12"]["hit"]:.2f} clean+on {r["S+12"]["clean_on"]:.2f}', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/runs', exist_ok=True)
    json.dump(dict(name=NAME, geo=GEO, seed=SEED, steps=STEPS, C=C, hist=hist, test=ev, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
