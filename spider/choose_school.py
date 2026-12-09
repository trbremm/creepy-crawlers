"""CHOOSE school (thread "Replace hand-written rules with trained skills", 2026-12-09; LOG 2026-12-09 07:47).
The GAP rings (spider/gap_school.py v1-v4) failed in the web for one reason: with several near-equal gaps the ring lit more than one, its arrow
pointed between them, onto a radius already there. The antennae's commit school failed the same way (LOG 2026-12-09 00:51: hold a side,
cannot pick and keep one). Both need one skill: **pick ONE of several near-equal peaks on a ring and light only it**. This school trains that
skill alone, on made-up fields, so it can be stacked under both.

The ring: N columns, one shared eye-style part (vision/eye.Part: 16 points, trained input gains and read-out per point; vision/stack.Stack,
averaged links, density 0.5-3x per batch, jitter 0.05). Input channels per column: the field value f_i and (HUB=1) the hub: the mean of all
column read-outs one tick earlier (the wheel: every column hears one shared average, the zeroth moment of the ring's own read-out).
Target: a bump of height h at the chosen peak, 0.6 column wide, zero elsewhere; h = the peak's own value (so the choice carries how strong it
is). Any peak within TIE of the highest is a right answer (loss = the smallest over them): the ring must break ties itself.
Fields: 1-6 smooth peaks (width 0.6-2 columns) at random places on a floor; in TIEP of the scenes the top two or three are within 5%.
Sequences of 3 fields x 40 ticks, state carried (follow the current input; a new field may move the winner).
  SEED=1 HUB=1 python spider/choose_school.py -> library/parts/choose[_nohub]_avg_s<seed>.{pt,json}, spider/results/choose_school*_s<seed>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); VIS = os.path.join(HERE, '..', 'vision')
for p in (HERE, LIB, VIS):
    if p not in sys.path: sys.path.insert(0, p)
import lib, eye as EYE, stack as SKV
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS, HUB = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')), int(os.environ.get('HUB', '1'))
NS = [int(v) for v in os.environ.get('NS', '12,16,20').split(',')]
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]
TSC, SCORE, NSC, BATCH, TIE, TIEP, SIG = 40, 15, 3, 32, 0.95, 0.5, 0.6
TAG = os.environ.get('TAG', '' if HUB else '_nohub')
ALPHA = SKV.W2.ALPHA


def fields(B, N, rng):
    """-> f [B, NSC, N] and, per scene, the right answers [(column angle, height)]"""
    ph = 2 * np.pi * np.arange(N) / N; F = np.zeros((B, NSC, N), np.float32); Y = []
    for b in range(B):
        ys = []
        for j in range(NSC):
            k = int(rng.integers(1, 7)); c = rng.uniform(0, 2 * np.pi, k); w = rng.uniform(0.6, 2.0, k) * 2 * np.pi / N; h = rng.uniform(0.2, 1.0, k)
            if k > 1 and rng.random() < TIEP:
                n = min(k, int(rng.integers(2, 4))); top = rng.uniform(0.5, 1.0); h[:n] = top * (1 - 0.05 * rng.random(n))
            dd = np.remainder(ph[None] - c[:, None] + np.pi, 2 * np.pi) - np.pi; P = h[:, None] * np.exp(-dd ** 2 / (2 * w[:, None] ** 2))
            f = P.max(0); F[b, j] = f
            near = np.argmin(np.abs(dd), 1); top = f.max()                         # a peak counts where it is the field at its own centre
            win = [(float(c[i]), float(P[i, near[i]])) for i in range(k) if P[i, near[i]] >= f[near[i]] - 1e-6 and P[i, near[i]] >= TIE * top]
            if not win: win = [(float(ph[int(np.argmax(f))]), float(top))]
            ys.append(win)
        Y.append(ys)
    return torch.tensor(F), Y


def patterns(cands, N):
    """[(angle, height)] -> [k, N] target bumps"""
    ph = 2 * math.pi * torch.arange(N) / N; c = torch.tensor([a for a, _ in cands]); h = torch.tensor([v for _, v in cands])
    d = torch.remainder(ph[None] - c[:, None] + math.pi, 2 * math.pi) - math.pi; return h[:, None] * torch.exp(-(d / (2 * math.pi / N)) ** 2 / (2 * SIG ** 2))


class Ring:
    """the eye-style ring with the hub channel; step(f [B, N]) -> read-outs [B, N]. Differentiable in the part."""
    def __init__(self, p, N, m=1.0, rng=None, B=1):
        self.S = SKV.Stack([p], N, m, rng or np.random.default_rng(0), jitter=(m != 1)); self.N = N; self.h = torch.zeros(B, self.S.n); self.hub = torch.zeros(B, 1)

    def step(self, f, noise=0.0):
        S = self.S; x = torch.stack([f, self.hub.expand_as(f)], -1) if HUB else f[..., None]       # [B, N, C]
        drive = (x[:, S.col] * S.gin).sum(-1) + S.bias
        self.h = (1 - ALPHA) * self.h + ALPHA * torch.tanh(S.A * self.h + self.h @ S.W.T + drive)
        if noise: self.h = self.h + noise * torch.randn_like(self.h)
        o = S.readout(self.h)[:, 0]; self.hub = o.mean(1, keepdim=True); return o


def run(p, F, N, m, rng, noise=0.0):
    """F [B, NSC, N] -> read-outs [B, NSC * TSC, N]"""
    R = Ring(p, N, m, rng, F.shape[0]); out = []
    for j in range(NSC):
        for t in range(TSC): out.append(R.step(F[:, j], noise))
    return torch.stack(out, 1)


def loss_fn(o, Y, N):
    tot = 0.0
    for j in range(NSC):
        oj = o[:, (j + 1) * TSC - SCORE:(j + 1) * TSC]
        for b in range(o.shape[0]):
            pat = patterns(Y[b][j], N); tot = tot + ((oj[b][None] - pat[:, None]) ** 2).mean((1, 2)).min()
    return tot / (NSC * o.shape[0])


def arrow(o):
    N = o.shape[-1]; ph = 2 * math.pi * torch.arange(N) / N
    return torch.stack([(o * torch.cos(ph)).sum(-1), (o * torch.sin(ph)).sum(-1)], -1) * (2.0 / N)


@torch.no_grad()
def score(p, N, m, rng, B=96, seed=0):
    """per scene: the ring arrow's angle to the nearest right peak; 'one' = within 0.5 column of a right peak; 'split' = the arrow is more than
    a column from every peak (pointing between them); height error of the lit bump (decoded from the arrow length)"""
    F, Y = fields(B, N, np.random.default_rng(seed)); o = run(p, F, N, m, rng); col = 2 * math.pi / N; e, he, tie = [], [], []
    ul = float(torch.hypot(*arrow(patterns([(0.0, 1.0)], N))[0]))
    for j in range(NSC):
        mv = arrow(o[:, (j + 1) * TSC - SCORE:(j + 1) * TSC].mean(1))
        for b in range(B):
            g = math.atan2(float(mv[b, 1]), float(mv[b, 0])); c = np.array([a for a, _ in Y[b][j]])
            d = np.abs(np.remainder(c - g + np.pi, 2 * np.pi) - np.pi).min(); e.append(d / col)
            he.append(abs(float(torch.hypot(*mv[b])) / ul - Y[b][j][0][1])); tie.append(len(Y[b][j]) > 1)
    e, tie = np.array(e), np.array(tie)
    return dict(one=float((e < 0.5).mean()), one_ties=float((e[tie] < 0.5).mean()) if tie.any() else None, split=float((e > 1).mean()),
                err_cols_med=float(np.median(e)), h_err=float(np.mean(he)))


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 23); net = EYE.Part(SEED, 2 if HUB else 1); opt = torch.optim.Adam(net.parameters(), lr=0.01)
    t0 = time.time(); hist = []; name = f'choose{TAG}_avg_s{SEED}'
    for step in range(1, STEPS + 1):
        N = int(rng.choice(NS)); m = float(rng.choice(MS)); F, Y = fields(BATCH, N, rng)
        o = run(net.params(), F, N, m, rng, SKV.W2.NOISE); loss = loss_fn(o, Y, N)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 100 == 0 or step == 1:
            hist.append(dict(step=step, N=N, m=m, loss=round(loss.item(), 5))); print(f'choose{TAG} s{SEED} step {step} N {N} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
        if step % 500 == 0: lib.save(name, net.params(True), dict(kind='ring', job='choose', seed=SEED, note=f'checkpoint step {step}'))
    p = net.params(True); sc = {}
    for N in (12, 16, 24, 32):
        for m in (0.5, 1.0, 2.0, 3.0):
            if N != 16 and m != 1.0: continue
            sc[f'N{N}_m{m:g}'] = score(p, N, m, np.random.default_rng(int(100 * m) + N), seed=777 + N)
            print(f'{name} test N {N} m {m}: {sc[f"N{N}_m{m:g}"]}', flush=True)
    meta = dict(kind='ring', job='choose', seed=SEED, runtime='spider/choose_school.py:Ring (eye-style part, vision/stack.Stack)',
                port=dict(slots='ring of N columns, one shared part', fields=['field value per column'] + (['hub: mean of the read-outs one tick earlier'] if HUB else []),
                          outputs=['read-out per column: one bump at the chosen peak, height = its value; answer = ring arrow']),
                school=dict(script='spider/choose_school.py', env=dict(SEED=SEED, STEPS=STEPS, HUB=HUB, NS=NS, MS=MS, TAG=TAG)),
                rule='averaged links (divided by density), density 0.5-3x per batch with jitter 0.05', scores=sc, ready=None,
                bar="'one' >= 0.9 at N 16 1x-3x, also on ties; in the web as good as the hand pick", minutes=round((time.time() - t0) / 60, 1))
    lib.save(name, p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/choose_school{TAG}_s{SEED}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
