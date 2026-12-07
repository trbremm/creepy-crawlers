"""A twist as an OPERATION on a trained looping volume (owner, 2026-12-07: "Oh moubius was my mistake here. But now I wonder if it could
be an operation").   AXIS=<0|1> python twist.py   -> results/twist_A<axis>.json
Nothing is trained here. The looping cylinders trained on end-around-carry addition (runs/modadd_cyl_loop_D1_A<axis>_s<1|2|3>.pt) are
loaded and their geometry is changed; then we ask WHICH function the changed volume computes.
Operations (all only change where points are, so only distances change):
  none        - as trained;
  twist_half  - every slice is turned a little further than the one before it, half a turn in total round the loop;
  twist_full  - the same, a whole turn in total (control: the loop closes on itself exactly as before, only the local turning differs);
  seam_half   - no gradual turning: at ONE place in the loop the next slice is seen turned by half a turn;
  seam_mirror - at one place the next slice is seen mirrored (left and right of the cross-section swapped): the true Moebius join.
Candidate functions the result is compared with (share of 200 sums exactly equal):
  wrap     - carry out of the top goes into the bottom (what was trained; a + b mod 2^n - 1);
  wrap_inv - the OPPOSITE of the top carry goes into the bottom (the arithmetic of 2^n + 1);
  carry0   - nothing goes into the bottom (plain addition, top carry dropped);  carry1 - a carry always goes into the bottom."""
import os, sys, json, math
import numpy as np, torch
os.environ.setdefault('D', '1'); os.environ.setdefault('GEO', 'cyl_loop')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA
K = W2.K; OP = dict(kind='none')


def bands(self, T):
    r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]; s = (t + z).reshape(-1); rr, th = r.repeat(T), self.th.repeat(T); N = T * K
    si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = (si[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K); u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]; dz = raw - T * torch.round(raw / T); cross = torch.round(raw / T)                      # cross != 0: the pair is joined across the seam
    thJ = th[J]
    if OP['kind'] in ('twist_half', 'twist_full'): thJ = thJ + (math.pi if OP['kind'] == 'twist_half' else 2 * math.pi) * dz / T
    if OP['kind'] == 'seam_half': thJ = thJ + math.pi * (cross != 0)
    if OP['kind'] == 'seam_mirror': thJ = torch.where(cross != 0, -thJ, thJ)
    dv = torch.stack([rr[J] * torch.cos(thJ) - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N


ORIG = W2.Vol.bands                                                                                      # the untouched geometry (needed for the open cylinder)
W2.Vol.bands = bands


def targets(a, b):
    """-> dict of candidate sums [B, n]"""
    B, n = a.shape; out = {}
    def add(cin):
        c = cin.copy(); s = np.zeros((B, n), int)
        for t in range(n): v = a[:, t] + b[:, t] + c; s[:, t] = v % 2; c = v // 2
        return s, c
    _, c0 = add(np.zeros(B, int)); out['wrap'] = add(c0)[0]; out['carry0'] = add(np.zeros(B, int))[0]; out['carry1'] = add(np.ones(B, int))[0]
    # opposite of the top carry into the bottom: the top carry itself depends on the carry-in, so take the consistent solution if there is one, else the one from carry-in 0
    s1, c1 = add(np.ones(B, int)); s0, c0b = add(np.zeros(B, int)); inv = np.where((c0b == 1)[:, None], s0, s1)       # carry-in 0 consistent iff top carry 1; carry-in 1 consistent iff top carry 0
    out['wrap_inv'] = inv
    return out


@torch.no_grad()
def main():
    res = {}
    for seed in (1, 2, 3):
        net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/modadd_cyl_loop_D1_A{W2.AXIS}_s{seed}.pt')['state'])
        for kind in ('none', 'twist_half', 'twist_full', 'seam_half', 'seam_mirror'):
            OP['kind'] = kind
            for n in (8, 16, 32, 64, 128):
                rng = np.random.default_rng(999 + n); x, _ = MA.batch(rng, 200, n); p = (MA.run(net, x, n, [3 * n])[0] > 0).numpy().astype(int); tg = targets(x[..., 0].numpy(), x[..., 1].numpy())
                r = {k: float((p == v).all(1).mean()) for k, v in tg.items()}; r['bits_wrap'] = float((p == tg['wrap']).mean()); res[f's{seed}_{kind}_{n}'] = r
                print(f"axis {W2.AXIS} seed {seed} {kind:11s} {n:3d} bits: " + '  '.join(f'{k} {v:.2f}' for k, v in r.items()), flush=True)
    json.dump(res, open(f'{HERE}/results/twist_A{W2.AXIS}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
