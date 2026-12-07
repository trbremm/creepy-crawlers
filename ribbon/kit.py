"""Use the kit: place seams where the trained loops never saw them and check the design rule (owner, 2026-12-07: finding operations is the prize).
  python kit.py -> results/kit.json     Nothing is trained.
Design rule to be tested: "the carry is turned over at every seam, and nowhere else".
The 6 loops trained on the inverted carry with ONE seam at the bottom join (3 with a half-turn seam, 3 with a mirror seam) are given
arrangements of seams they never saw. Join j is the one between slice j-1 and slice j (join 0 is where the loop closes). For each
arrangement the prediction of the design rule is computed and compared with what the volume answers (share of 200 sums exactly equal);
`trained` = share equal to the trained function (one seam at join 0), to show the answers really changed.
Arrangements: none | one at a random join | two side by side | three at random joins | four at random joins | one at every second join.
Each also with the OTHER kind of seam than the volume was trained with (swap)."""
import os, sys, json, math
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA
K = W2.K; OP = dict(kind='seam_half', joins=[0])


def bands(self, T):
    r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]; s = (t + z).reshape(-1); rr, th = r.repeat(T), self.th.repeat(T); N = T * K
    si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = (si[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K); u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]; dz = raw - T * torch.round(raw / T); a, b = I // K, J // K; step = ((b - a + T // 2) % T) - T // 2                       # slices from the listener to the neighbour, the short way round (-2..2)
    seam = torch.zeros(T); seam[OP['joins']] = 1; cnt = torch.zeros(len(I))
    for k in (1, 2):                                                                                                                     # joins crossed on the way: going up from slice a, join a+1, a+2; going down, join a, a-1
        cnt = cnt + (step >= k) * seam[(a + k) % T] + (step <= -k) * seam[(a - k + 1) % T]
    thJ = th[J] + math.pi * cnt if OP['kind'] == 'seam_half' else torch.where(cnt % 2 == 1, -th[J], th[J])
    dv = torch.stack([rr[J] * torch.cos(thJ) - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N


W2.Vol.bands = bands


def predict(a, b, joins):
    """sums with the carry turned over at every listed join; the carry-in at bit 0 is the (possibly turned) carry out of the top"""
    B, n = a.shape; fl = np.zeros(n, int); fl[list(joins)] = 1
    def add(cin):
        c = cin.copy(); s = np.zeros((B, n), int)
        for t in range(n):
            if t > 0 and fl[t]: c = 1 - c
            v = a[:, t] + b[:, t] + c; s[:, t] = v % 2; c = v // 2
        return s, c
    s0, c0 = add(np.zeros(B, int)); s1, c1 = add(np.ones(B, int)); ok0 = (c0 ^ fl[0]) == 0; ok1 = (c1 ^ fl[0]) == 1
    return s0, s1, ok0, ok1                                                                                                              # both candidate sums and whether each one's carry is consistent round the loop


@torch.no_grad()
def main():
    res = {}; g = np.random.default_rng(7)
    for n in (16, 32):
        arr = dict(none=[], one=[int(g.integers(1, n))], side_by_side=[5, 6], three=sorted(g.choice(n, 3, replace=False).tolist()), four=sorted(g.choice(n, 4, replace=False).tolist()), every_second=list(range(0, n, 2)))
        rng = np.random.default_rng(999 + n); x, _ = MA.batch(rng, 200, n); A, Bb = x[..., 0].numpy(), x[..., 1].numpy(); t0, t1, k0, k1 = predict(A, Bb, [0]); trained = np.where(k0[:, None], t0, t1)
        for kind in ('seam_half', 'seam_mirror'):
            for seed in (1, 2, 3):
                net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/twistadd_inv_{kind}_s{seed}.pt')['state'])
                for name, joins in arr.items():
                    for swap in (False, True):
                        OP['kind'] = ({'seam_half': 'seam_mirror', 'seam_mirror': 'seam_half'}[kind] if swap else kind); OP['joins'] = joins
                        p = (MA.run(net, x, n, [3 * n])[0] > 0).numpy().astype(int); s0, s1, ok0, ok1 = predict(A, Bb, joins); cons = ok0 | ok1; ok = (ok0 & (p == s0).all(1)) | (ok1 & (p == s1).all(1)); tg = np.where(ok0[:, None], s0, s1)   # where two carries are consistent, either answer counts
                        r = dict(joins=joins, design=float(ok.mean()), design_consistent_only=float(ok[cons].mean()), n_consistent=int(cons.sum()), n_two_answers=int((ok0 & ok1).sum()), trained=float((p == trained).all(1).mean()), bits=float((p == tg).mean()))
                        res[f'{kind}_s{seed}_n{n}_{name}' + ('_swap' if swap else '')] = r
                        print(f"{kind:11s} s{seed} {n:2d} bits {name:12s}{' other kind' if swap else '          '} joins {str(joins):28s} as designed {r['design']:.2f} (where a carry exists: {r['design_consistent_only']:.2f}, {r['n_consistent']} sums)  as trained {r['trained']:.2f}", flush=True)
    json.dump(res, open(f'{HERE}/results/kit.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
