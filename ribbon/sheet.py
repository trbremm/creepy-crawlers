"""Train along one direction, then turn the direction (owner, 2026-12-07: "maybe if one dimension is trained, and then rotated" -> "do that").
  SEED=1 python sheet.py  -> runs/sheet_s<seed>.pt, results/sheet_s<seed>.json
A flat sheet of cells (spacing 1), K = 8 points per cell at learned places (x, y inside the cell, height z in a slab of thickness 1);
the same 8 points in every cell (one rule). No links: what point j sends to point i is
    sum_k band_k(d) * B_k  +  sum_k band_k(d) * G_k * (displacement . u) / d
(4 distance bands as ribbon/wave2.py; u = the direction, a unit vector in the sheet; B, G learned). One number per point.
Task: plain binary addition (a + b mod 2^n, carry out dropped), one bit pair per cell, LOW bit at the start of a line; several numbers side by side
on parallel lines. Trained with u = x (numbers along rows; 4 rows of 8 bits), 4,000 steps, noise 0.05, settle 16-24 steps (scored there and 8 later).
Tests (no training): along rows with u = x (as trained) at 8/16/32/64 bits; along COLUMNS with u turned to y, points left where they are (the test);
along columns with u = y and the points' places also turned a quarter turn (control: must equal the trained result exactly);
disturbance: rows with u = x, while a second direction term u = y is switched on (same learned G) and a second set of numbers is fed in along the
columns through the same input gains: share of row sums still right (one number per point cannot carry both answers; this measures crosstalk)."""
import os, sys, json, time, math
import numpy as np, torch, torch.nn.functional as Fn
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); E = lambda k, d: type(d)(os.environ.get(k, d))
SEED, STEPS, K, REACH, ALPHA, NOISE, LR, BATCH = E('SEED', 1), E('STEPS', 4000), 8, 1.6, 0.5, 0.05, 0.01, 32
CENTRES, BW = torch.tensor([0.0, 0.4, 0.8, 1.2]), 0.3


class Sheet(torch.nn.Module):
    def __init__(s, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); u = torch.rand(K, 3, generator=g).clamp(0.05, 0.95)
        s.p_raw = torch.nn.Parameter(torch.log(u / (1 - u)))                                                     # x, y in the cell, height z (all in 0..1)
        s.B = torch.nn.Parameter(0.3 * torch.randn(4, generator=g)); s.G = torch.nn.Parameter(0.3 * torch.randn(4, generator=g)); s.A = torch.nn.Parameter(0.3 * torch.randn(1, generator=g))
        s.bias = torch.nn.Parameter(0.1 * torch.randn(K, generator=g)); s.gin = torch.nn.Parameter(0.5 * torch.randn(K, 2, generator=g)); s.ro = torch.nn.Parameter(0.5 * torch.randn(K, generator=g)); s.c = torch.nn.Parameter(torch.zeros(1))

    def place(s, turn=False):
        p = torch.sigmoid(s.p_raw)
        if turn: p = torch.stack([1 - p[:, 1], p[:, 0], p[:, 2]], 1)                                            # a quarter turn of the cell's contents about its centre
        return p

    def weights(s, NX, NY, dirs, turn=False):
        p = s.place(turn); cx, cy = torch.meshgrid(torch.arange(NX, dtype=torch.float32), torch.arange(NY, dtype=torch.float32), indexing='ij')
        P = torch.stack([cx[..., None] + p[:, 0], cy[..., None] + p[:, 1], p[:, 2].expand(NX, NY, K)], -1).reshape(-1, 3)   # [N, 3], order: cell x, cell y, point
        dv = P[None] - P[:, None]; d = torch.sqrt((dv ** 2).sum(-1) + 1e-9); win = torch.clamp(1 - (d / REACH) ** 2, min=0) ** 2 * (1 - torch.eye(len(P)))
        bd = win[..., None] * torch.exp(-((d[..., None] - CENTRES) / BW) ** 2); W = bd @ s.B
        for u in dirs: W = W + (bd @ s.G) * (dv[..., 0] * u[0] + dv[..., 1] * u[1]) / d
        return W                                                                                                   # W[i, j]: what j sends to i

    def run(s, W, bits, NX, NY, steps, noise=0.0):
        """bits [B, NX, NY, 2] (+-1 inputs); returns read-outs per cell [B, NX, NY] at each requested step"""
        Bn = bits.shape[0]; drive = (bits[:, :, :, None, :] * s.gin).sum(-1).reshape(Bn, -1) + s.bias.repeat(NX * NY); h = torch.zeros_like(drive); out = {}
        for st in range(1, max(steps) + 1):
            h = (1 - ALPHA) * h + ALPHA * torch.tanh(s.A * h + h @ W.T + drive)
            if noise: h = h + noise * torch.randn_like(h)
            if st in steps: out[st] = (h.reshape(Bn, NX, NY, K) * s.ro).sum(-1) + s.c
        return [out[st] for st in steps]


def problems(rng, B, n, lines, along='x'):
    """lines numbers of n bits laid along x (rows) or along y (columns); returns +-1 inputs [B, NX, NY, 2] and target bits"""
    a = rng.integers(0, 2, (B, lines, n)); b = rng.integers(0, 2, (B, lines, n)); s = np.zeros_like(a); c = np.zeros((B, lines), int)
    for t in range(n): v = a[..., t] + b[..., t] + c; s[..., t] = v % 2; c = v // 2
    x = np.stack([a, b], -1) * 2.0 - 1; X, Y = (np.transpose(x, (0, 2, 1, 3)), np.transpose(s, (0, 2, 1))) if along == 'x' else (x, s)
    return torch.tensor(X, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32)                         # along x: [B, n, lines, ...]; along y: [B, lines, n, ...]


@torch.no_grad()
def evaluate(net, rng_seed=999):
    out = {}; ex, ey = (1.0, 0.0), (0.0, 1.0)
    for n in (8, 16, 32, 64):
        rng = np.random.default_rng(rng_seed + n); X, Y = problems(rng, 100, n, 4, 'x'); S = 3 * n
        p = net.run(net.weights(n, 4, [ex]), X, n, 4, [S])[0] > 0; out[f'rows_u=x_{n}'] = float((p == (Y > 0)).all(1).float().mean())   # per number (one row) exact
        rng = np.random.default_rng(rng_seed + n); Xc, Yc = problems(rng, 100, n, 4, 'y')
        p = net.run(net.weights(4, n, [ey]), Xc, 4, n, [S])[0] > 0; out[f'cols_u=y_{n}'] = float((p == (Yc > 0)).all(2).float().mean())
        p = net.run(net.weights(4, n, [ey], turn=True), Xc.flip(1), 4, n, [S])[0] > 0; out[f'cols_u=y_turned_{n}'] = float((p == (Yc.flip(1) > 0)).all(2).float().mean())   # a quarter turn also reverses the order of the lines
        p = net.run(net.weights(4, n, [ex]), Xc, 4, n, [S])[0] > 0; out[f'cols_u=x_{n}'] = float((p == (Yc > 0)).all(2).float().mean())   # wrong direction (reference)
        if n <= 32:                                                                                                # disturbance on a square n x n sheet
            rng = np.random.default_rng(rng_seed + 7 * n); Xr, Yr = problems(rng, 60, n, n, 'x'); Xq, _ = problems(rng, 60, n, n, 'y')
            p = net.run(net.weights(n, n, [ex]), Xr, n, n, [S])[0] > 0; out[f'square_rows_alone_{n}'] = float((p == (Yr > 0)).all(1).float().mean())
            p = net.run(net.weights(n, n, [ex, ey]), Xr, n, n, [S])[0] > 0; out[f'square_rows_+y_term_{n}'] = float((p == (Yr > 0)).all(1).float().mean())
            p = net.run(net.weights(n, n, [ex, ey]), Xr + Xq, n, n, [S])[0] > 0; out[f'square_rows_+y_term_+y_numbers_{n}'] = float((p == (Yr > 0)).all(1).float().mean())
    return out


if __name__ == '__main__':
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 100); net = Sheet(SEED); opt = torch.optim.Adam(net.parameters(), lr=LR); hist = []; t0 = time.time(); name = f'sheet_s{SEED}' + os.environ.get('TAG', '')
    for step in range(1, STEPS + 1):
        X, Y = problems(rng, BATCH, 8, 4, 'x'); W = net.weights(8, 4, [(1.0, 0.0)]); S = int(rng.integers(16, 25)); l1, l2 = net.run(W, X, 8, 4, [S, S + 8], NOISE)
        loss = (Fn.binary_cross_entropy_with_logits(l1, Y) + Fn.binary_cross_entropy_with_logits(l2, Y)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 500 == 0 or step == 1:
            acc = float(((l1 > 0) == (Y > 0)).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{name} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    ev = evaluate(net)
    for k, v in ev.items(): print(f'{name} {k}: {v:.3f}', flush=True)
    json.dump(dict(seed=SEED, steps=STEPS, hist=hist, test=ev, place=net.place().tolist(), minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{name}.pt')
