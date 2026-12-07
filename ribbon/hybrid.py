"""Hybrid loops from two trained volumes (owner, 2026-12-07: "I have the feeling that shapes will matter for combining volumes more than for
the learning itself"; test planned in LOG 11:51).   python hybrid.py [CHECK=1] -> results/hybrid.json
All volumes: inverted carry, one half-turn seam at join 0 (twistadd_inv_seam_half_s*, layout_*_s*), one number per point, 16 points per slice.
A hybrid loop of n slices gives every slice an owner, A or B. A point takes its place (radius, angle, height), bias, input gains and answer
weight from its own slice's owner; what point j sends to point i is computed with the LISTENER's distance curve (B) and axis curve (G), and its
self term (A) too; each slice's answer uses its owner's offset c. No training.
Arrangements: `half` (A owns slices n/4 .. 3n/4 - 1, B the rest, so the seam at join 0 lies inside B), `alt` (slices alternate A, B, A, ...).
Score: share of 200 sums exactly as designed (carry turned over at the seam; SF.predict), at 16 and 32 bits, settled 3n steps; and the share of
bits right on A's slices and on B's slices separately. Ordered pairs (A, B) of the volumes that learned the task (>= 95% exact at 32 bits), and
each volume with itself (must equal the volume alone: CHECK=1 compares with modadd.run + seamfun.bands).
Also per pair: how different the two layouts are after training (mean distance between matched points, best one-to-one matching, in a slice)."""
import os, sys, json, time, math, itertools
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
from scipy.optimize import linear_sum_assignment
torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA, seamfun as SF
K = W2.K

VOLS = dict(rand1=('twistadd_inv_seam_half_s1', 'seed1', 1), rand2=('twistadd_inv_seam_half_s2', 'seed2', 2), rand3=('twistadd_inv_seam_half_s3', 'seed3', 3),
            seed1L_w2=('layout_seed1_s2', 'seed1', 2), seed2L_w1=('layout_seed2_s1', 'seed2', 1), seed3L_w1=('layout_seed3_s1', 'seed3', 1),
            **{f'{L}{s}': (f'layout_{L}_s{s}', L, s) for L in ('spread', 'surface', 'clusters', 'axis') for s in (1, 2, 3)})


def load(file):
    net = W2.Vol(1); net.load_state_dict(torch.load(f'{HERE}/runs/{file}.pt', map_location='cpu')['state']); sd = net.state_dict()
    return dict(r=torch.sigmoid(sd['r_raw']), th=sd['th'], z=torch.sigmoid(sd['z_raw']), B=sd['B'].reshape(4), G=sd['G'].reshape(4), A=sd['A'].reshape(()),
                bias=sd['bias'][:, 0], gin=sd['gin'][:, 0, :], ro=sd['ro'][:, 0], c=sd['c'].reshape(()), net=net)


def weights(P, owner, T, joins=(0,)):
    """dense W[i, j] (what j sends to i) for a loop of T slices whose slice t belongs to P[owner[t]]; half-turn marks at `joins`"""
    N = T * K; sl = torch.arange(N) // K; pt = torch.arange(N) % K; o = torch.tensor(owner)[sl]
    get = lambda key: torch.stack([P[0][key], P[1][key]])[o, pt]
    r, th, z = get('r'), get('th'), get('z'); s = sl.float() + z
    off = torch.arange(-2, 3); sj = (sl[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K); u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]; dz = raw - T * torch.round(raw / T); a, b = I // K, J // K; step = ((b - a + T // 2) % T) - T // 2
    seam = torch.zeros(T); seam[list(joins)] = 1; cnt = torch.zeros(len(I))
    for k in (1, 2): cnt = cnt + (step >= k) * seam[(a + k) % T] + (step <= -k) * seam[(a - k + 1) % T]
    thJ = th[J] + math.pi * cnt
    dv = torch.stack([r[J] * torch.cos(thJ) - r[I] * torch.cos(th[I]), r[J] * torch.sin(thJ) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    Bl = torch.stack([P[0]['B'], P[1]['B']])[o[I]]; Gl = torch.stack([P[0]['G'], P[1]['G']])[o[I]]                 # the listener's curves
    w = (bd * Bl).sum(1) + (bd * Gl).sum(1) * dz / d
    return torch.zeros(N, N).index_put((I, J), w, accumulate=True), o, pt


@torch.no_grad()
def run(P, owner, bits, T, steps):
    W, o, pt = weights(P, owner, T)
    def get(key): v = torch.stack([P[0][key], P[1][key]]); return v[o, pt] if v.dim() > 1 else v[o]
    x = (2 * bits - 1).float(); gin = get('gin'); drive = (x.repeat_interleave(K, 1) * gin[None]).sum(-1) + get('bias')
    Aself = get('A'); ro = get('ro'); c = torch.stack([P[0]['c'], P[1]['c']])[torch.tensor(owner)]
    h = torch.zeros_like(drive)
    for _ in range(steps): h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(Aself * h + h @ W.T + drive)
    return (h * ro).reshape(len(bits), T, K).sum(-1) + c


def arrangement(name, T):
    if name == 'half': return [0 if T // 4 <= t < 3 * T // 4 else 1 for t in range(T)]
    if name == 'alt': return [t % 2 for t in range(T)]


def score(P, name, n, data):
    x, A, Bb = data; ow = arrangement(name, n); p = (run(P, ow, x, n, 3 * n) > 0).numpy().astype(int)
    s0, s1, ok0, ok1 = SF.predict(A, Bb, [0], 'not'); want = np.where(ok0[:, None], s0, s1); cons = ok0 | ok1
    hit = (ok0 & (p == s0).all(1)) | (ok1 & (p == s1).all(1)); ow = np.array(ow)
    return dict(exact=float(hit[cons].mean()), bits_A=float((p == want)[:, ow == 0].mean()), bits_B=float((p == want)[:, ow == 1].mean()))


def layout_gap(P, Q):
    pts = lambda X: torch.stack([X['r'] * torch.cos(X['th']), X['r'] * torch.sin(X['th']), X['z']], 1).numpy()
    a, b = pts(P), pts(Q); C = np.linalg.norm(a[:, None] - b[None], axis=-1); i, j = linear_sum_assignment(C); return float(C[i, j].mean())


if __name__ == '__main__':
    t0 = time.time(); P = {}
    for k, (f, L, w) in VOLS.items():
        r = json.load(open(f'{HERE}/results/{f}.json'))['test']['32']; r = r['exact'] if isinstance(r, dict) else r
        if r >= 0.95: P[k] = load(f)
    print('volumes used:', list(P), flush=True)
    data = {}
    for n in (16, 32):
        x, _ = MA.batch(np.random.default_rng(999 + n), 200, n); data[n] = (x, x[..., 0].numpy(), x[..., 1].numpy())
    if os.environ.get('CHECK'):
        SF.OP['mark'] = 'half'; SF.OP['joins'] = [0]
        for k in P:
            mine = run((P[k], P[k]), arrangement('alt', 16), data[16][0], 16, 48); ref = MA.run(P[k]['net'], data[16][0], 16, [48])[0]
            print(f'check {k}: largest difference from the volume alone {float((mine - ref).abs().max()):.2e}', flush=True)
        sys.exit()
    out = []
    for a, b in itertools.product(P, P):
        fa, La, wa = VOLS[a]; fb, Lb, wb = VOLS[b]
        kind = 'self' if a == b else 'same start' if La == Lb else 'same weights' if wa == wb else 'both differ'
        rec = dict(A=a, B=b, kind=kind, gap=layout_gap(P[a], P[b]))
        for name in ('half', 'alt'):
            for n in (16, 32): rec[f'{name}_{n}'] = score((P[a], P[b]), name, n, data[n])
        out.append(rec)
        print(f"{a:10s} + {b:10s} {kind:12s} gap {rec['gap']:.2f}  half 16/32 {rec['half_16']['exact']:.2f} {rec['half_32']['exact']:.2f}  alt 16/32 {rec['alt_16']['exact']:.2f} {rec['alt_32']['exact']:.2f}  {time.time() - t0:.0f}s", flush=True)
    json.dump(out, open(f'{HERE}/results/hybrid.json', 'w'), indent=1)
    for kind in ('self', 'same start', 'same weights', 'both differ'):
        R = [r for r in out if r['kind'] == kind]
        for key in ('half_32', 'alt_32'):
            e = np.array([r[key]['exact'] for r in R]); print(f'{kind:12s} {key}: {len(R)} pairs, >= 0.9 exact in {int((e >= .9).sum())}, median {np.median(e):.2f}', flush=True)
