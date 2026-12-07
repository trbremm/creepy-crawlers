"""Reviewer's independent check of the seam results (LOG 2026-12-07 04:53, 09:26). Own arithmetic, own test sums, own seam geometry (any set of joins).
   python review_check.py            (the 6 loops trained on the inverted carry with one seam; nothing is trained)
Join j is the join between slice j-1 and slice j; join 0 is where the loop closes (top bit -> bottom bit)."""
import os, sys, json, math, itertools
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
RIB = os.environ.get('RIBBON', os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RIB)
import numpy as np, torch
import wave2 as W2, modadd as MA
K = W2.K; OP = dict(kind='seam_half', joins=(0,))


def bands(self, T):
    """the looping cylinder with a seam at every join in OP['joins']: a pair of points that is linked across an odd number of seams sees the other point turned by half a turn (or mirrored)"""
    r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); s = (torch.arange(T, dtype=torch.float32)[:, None] + z).reshape(-1); rr, th = r.repeat(T), self.th.repeat(T); N = T * K
    si = torch.arange(N) // K; pairs = []
    for off in range(-2, 3):
        sj = (si + off) % T; I = torch.arange(N)[:, None].expand(N, K).reshape(-1); J = (sj[:, None] * K + torch.arange(K)[None]).reshape(-1)
        cross = torch.zeros(N, dtype=torch.long)                                    # how many seams lie between slice si and slice si+off, walking the short way
        for step in range(1, abs(off) + 1):
            a = (si + (step if off > 0 else -step + 1)) % T                        # the join entered at this step is the one before slice a
            for j in OP['joins']: cross = cross + (a == (j % T)).long()
        pairs.append((I, J, torch.full((N * K,), float(off)), cross[:, None].expand(N, K).reshape(-1)))
    I = torch.cat([p[0] for p in pairs]); J = torch.cat([p[1] for p in pairs]); offs = torch.cat([p[2] for p in pairs]); cross = torch.cat([p[3] for p in pairs]) % 2 == 1
    if T < 5:                                                                        # (never used here) short loops would list a pair twice
        raise SystemExit('loop too short for this check')
    m = I != J; I, J, offs, cross = I[m], J[m], offs[m], cross[m]
    zz = z.repeat(T); dz = offs + zz[J] - zz[I]                                      # distance along the axis, the short way round
    thJ = th[J] + math.pi * cross if OP['kind'] == 'seam_half' else torch.where(cross, -th[J], th[J])
    dv = torch.stack([rr[J] * torch.cos(thJ) - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N


W2.Vol.bands = bands


def looped_sum(a, b, flips):
    """my own arithmetic. Bits in a ring; the carry going into bit t is turned over if t is in flips. Returns (sum bits or None, number of self-consistent carries)."""
    n = len(a); sols = []
    for x in (0, 1):                                                                 # x: the carry that leaves the top bit
        c = x; s = []
        for t in range(n):
            if t in flips: c = 1 - c
            v = int(a[t]) + int(b[t]) + c; s.append(v & 1); c = v >> 1
        if c == x: sols.append(s)
    return (sols[0] if len(sols) == 1 else None), len(sols)


def modcheck():
    """what the two ring arithmetics are, in plain numbers (all 8-bit pairs)"""
    n = 8; ok1 = tot1 = ok2 = tot2 = 0
    for A in range(256):
        for B in range(256):
            a = [(A >> t) & 1 for t in range(n)]; b = [(B >> t) & 1 for t in range(n)]
            s, k = looped_sum(a, b, ())
            if s is not None: S = sum(v << t for t, v in enumerate(s)); tot1 += 1; ok1 += (S % 255) == ((A + B) % 255)
            s, k = looped_sum(a, b, (0,))
            if s is not None: S = sum(v << t for t, v in enumerate(s)); tot2 += 1; ok2 += ((S + 1) % 257) == ((A + 1 + B + 1) % 257)
    print(f'plain ring = a + b modulo 2^n - 1: {ok1} of {tot1} pairs with one consistent carry (of 65536)')
    print(f'ring with one turn-over = (a+1) + (b+1) modulo 2^n + 1, written as result+1 ("diminished-one" numbers): {ok2} of {tot2} pairs with one consistent carry')


@torch.no_grad()
def main():
    modcheck(); rng = np.random.default_rng(4242); res = []
    cases = lambda n: [('as trained: one seam where the loop closes', (0,)), ('seam moved to join 3', (3,)), ('two seams: joins 0 and n/2', (0, n // 2)), ('two seams: joins 2 and 7', (2, 7)), ('three seams: joins 1, 6, 11', (1, 6, 11)),
                       ('four seams: joins 0, 4, 9, 13', (0, 4, 9, 13)), ('two seams side by side: joins 5 and 6', (5, 6)), ('no seam', ())]
    for n in (16, 32):
        A = rng.integers(0, 2, (300, n)); B = rng.integers(0, 2, (300, n)); x = torch.tensor(np.stack([A, B], -1))
        for kind in ('seam_half', 'seam_mirror'):
            for seed in (1, 2, 3):
                net = W2.Vol(seed); net.load_state_dict(torch.load(f'{RIB}/runs/twistadd_inv_{kind}_s{seed}.pt')['state']); OP['kind'] = kind
                for name, joins in cases(n):
                    OP['joins'] = joins; p = (MA.run(net, x, n, [3 * n])[0] > 0).numpy().astype(int); good = tot = 0; trained = 0
                    for i in range(len(A)):
                        s, k = looped_sum(A[i], B[i], set(joins)); s0, _ = looped_sum(A[i], B[i], {0})
                        if s is not None: tot += 1; good += int((p[i] == np.array(s)).all())
                        if s0 is not None: trained += int((p[i] == np.array(s0)).all())
                    res.append(dict(n=n, kind=kind, seed=seed, case=name, joins=list(joins), as_designed=good / max(1, tot), sums=tot, as_trained=trained / len(A))); print(f'{n:3d} bits {kind:11s} seed {seed} | {name:42s} | as designed {good}/{tot} | equal to the trained function {trained}/{len(A)}', flush=True)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'review_seam_check.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
