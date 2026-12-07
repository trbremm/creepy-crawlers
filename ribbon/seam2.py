"""Do seams compose? (owner, 2026-12-07: exploring to find operations "is still gold for me")   python seam2.py -> results/seam2.json
Nothing is trained. The 6 loops that learned the inverted carry with ONE seam (runs/twistadd_inv_seam_<half|mirror>_s<1|2|3>.pt) get a SECOND
seam of the same kind, half-way round the loop, and we ask what they compute now. Candidates:
  inv   - carry turned over at the bottom join only (what was trained);
  inv2  - carry turned over at BOTH joins (bottom and middle): what you get if a seam is a part that turns the carry over wherever it is put;
  wrap  - carry never turned over (two seams cancel);  mid - turned over at the middle only.
Also `moved`: the single seam moved from the bottom join to the middle (candidate: mid)."""
import os, sys, json, math
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA
K = W2.K; OP = dict(kind='seam_half', where='one')


def bands(self, T):
    r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]; s = (t + z).reshape(-1); rr, th = r.repeat(T), self.th.repeat(T); N = T * K
    si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = (si[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K); u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]; dz = raw - T * torch.round(raw / T); bottom = torch.round(raw / T) != 0; lo = lambda q: (q // K) < T // 2; middle = (lo(I) != lo(J)) & ~bottom
    cross = dict(one=bottom, two=bottom | middle, moved=middle)[OP['where']]
    thJ = th[J] + math.pi * cross if OP['kind'] == 'seam_half' else torch.where(cross, -th[J], th[J])
    dv = torch.stack([rr[J] * torch.cos(thJ) - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N


W2.Vol.bands = bands


def targets(a, b):
    """sums with the carry turned over at the bottom join and / or the middle join; the consistent carry-in is found by trying both"""
    B, n = a.shape; out = {}
    def add(cin, flip_mid):
        c = cin.copy(); s = np.zeros((B, n), int)
        for t in range(n):
            if flip_mid and t == n // 2: c = 1 - c
            v = a[:, t] + b[:, t] + c; s[:, t] = v % 2; c = v // 2
        return s, c
    for name, fb, fm in (('wrap', 0, 0), ('inv', 1, 0), ('mid', 0, 1), ('inv2', 1, 1)):
        s0, c0 = add(np.zeros(B, int), fm); s1, c1 = add(np.ones(B, int), fm); ok0 = (c0 ^ fb) == 0; out[name] = np.where(ok0[:, None], s0, s1)      # carry-in 0 is consistent if the (possibly turned) top carry is 0
    return out


@torch.no_grad()
def main():
    res = {}
    for kind in ('seam_half', 'seam_mirror'):
        for seed in (1, 2, 3):
            net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/twistadd_inv_{kind}_s{seed}.pt')['state']); OP['kind'] = kind
            for where in ('one', 'two', 'moved'):
                OP['where'] = where
                for n in (8, 16, 32, 64):
                    rng = np.random.default_rng(999 + n); x, _ = MA.batch(rng, 200, n); p = (MA.run(net, x, n, [3 * n])[0] > 0).numpy().astype(int); r = {k: float((p == v).all(1).mean()) for k, v in targets(x[..., 0].numpy(), x[..., 1].numpy()).items()}
                    res[f'{kind}_s{seed}_{where}_{n}'] = r; print(f"{kind:11s} seed {seed} seams {where:5s} {n:3d} bits: " + '  '.join(f'{k} {v:.2f}' for k, v in r.items()), flush=True)
    json.dump(res, open(f'{HERE}/results/seam2.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
