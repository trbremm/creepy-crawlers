"""More kinds of seam (owner, 2026-12-07: "yes let's find more seams", reviewer's suggestions 2 and 3).
A one-bit carry crossing a join can be passed on (plain join), turned over (`not`, the seam of twistadd.py), blocked (`zero`: what crosses
becomes 0) or forced (`one`: what crosses becomes 1). Marks (geometry at one join; everything else is the plain looping cylinder):
  half   - the next slice is seen turned by half a turn (as twistadd.py)
  mirror - seen mirrored
  gap    - seen 0.5 slice further away along the axis
  shift  - seen moved 0.6 sideways (across the cylinder)
Train:  MARK=gap FUN=zero SEED=1 python seamfun.py            -> runs/seamfun_<mark>_<fun>_s<seed>.pt, results/seamfun_<mark>_<fun>_s<seed>.json
        (one mark at join 0, 8 bits, 4,000 steps, as twistadd.py; then the kit test below)
Kit only on volumes trained elsewhere:  KIT=plain python seamfun.py  -> results/seamfun_kit_plain.json
        (the 6 plain loops of modadd.py that never saw a seam, with half-turn and mirror seams; design rule tested: `not`)
Kit test: marks of the volume's own kind at: none | one random join | two | three | four random | two side by side; 16 and 32 bits, 200 sums;
design rule "at every mark the carry becomes FUN(carry)"; share of sums exactly as designed (and, for comparison, as with no marks)."""
import os, sys, json, time, math
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA
K = W2.K; OP = dict(mark='half', joins=[0]); MARK, FUN = os.environ.get('MARK', 'half'), os.environ.get('FUN', 'zero')
GAP, SHIFT = 0.5, 0.6


def bands(self, T):
    r = torch.sigmoid(self.r_raw); z = torch.sigmoid(self.z_raw); t = torch.arange(T, dtype=torch.float32)[:, None]; s = (t + z).reshape(-1); rr, th = r.repeat(T), self.th.repeat(T); N = T * K
    si = torch.arange(N) // K; off = torch.arange(-2, 3); sj = (si[:, None] + off[None]) % T
    I = torch.arange(N)[:, None, None].expand(N, 5, K); J = (sj[:, :, None] * K + torch.arange(K)).expand(N, 5, K); u = torch.unique(I.reshape(-1) * N + J.reshape(-1)); I, J = u // N, u % N; m = I != J; I, J = I[m], J[m]
    raw = s[J] - s[I]; dz = raw - T * torch.round(raw / T); a, b = I // K, J // K; step = ((b - a + T // 2) % T) - T // 2
    seam = torch.zeros(T); seam[OP['joins']] = 1; up = torch.zeros(len(I)); dn = torch.zeros(len(I))
    for k in (1, 2): up = up + (step >= k) * seam[(a + k) % T]; dn = dn + (step <= -k) * seam[(a - k + 1) % T]
    cnt, sgn = up + dn, up - dn                                                                                         # marks crossed; signed (up minus down)
    thJ = th[J]; xs = torch.zeros(len(I))
    if OP['mark'] == 'half': thJ = thJ + math.pi * cnt
    if OP['mark'] == 'mirror': thJ = torch.where(cnt % 2 == 1, -thJ, thJ)
    if OP['mark'] == 'gap': dz = dz + GAP * sgn
    if OP['mark'] == 'shift': xs = SHIFT * sgn
    dv = torch.stack([rr[J] * torch.cos(thJ) + xs - rr[I] * torch.cos(th[I]), rr[J] * torch.sin(thJ) - rr[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2
    return I, J, win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2), dz / d, N


W2.Vol.bands = bands
F = dict(pass_=lambda c: c, not_=lambda c: 1 - c, zero=lambda c: 0 * c, one=lambda c: 0 * c + 1)


def predict(a, b, joins, fun):
    """carry becomes fun(carry) at every listed join (join 0 = where the loop closes). Returns the sums and which ones have a consistent carry
    (for each starting carry, run round the loop; it is consistent if fun(top carry) equals the carry we started with). Where both are consistent the
    lower start is taken; `two` marks those sums."""
    B, n = a.shape; f = F[{'not': 'not_', 'pass': 'pass_'}.get(fun, fun)]; fl = np.zeros(n, bool); fl[list(joins)] = True
    def add(cin):
        c = cin.copy(); s = np.zeros((B, n), int)
        for t in range(n):
            if t > 0 and fl[t]: c = f(c)
            v = a[:, t] + b[:, t] + c; s[:, t] = v % 2; c = v // 2
        return s, (f(c) if fl[0] else c)
    s0, e0 = add(np.zeros(B, int)); s1, e1 = add(np.ones(B, int)); ok0, ok1 = e0 == 0, e1 == 1
    return s0, s1, ok0, ok1


def batch(rng, B, n, joins, fun):
    a = rng.integers(0, 2, (B, n)); b = rng.integers(0, 2, (B, n)); s0, s1, ok0, ok1 = predict(a, b, joins, fun)
    return torch.tensor(np.stack([a, b], -1)), torch.tensor(np.where(ok0[:, None], s0, s1), dtype=torch.float32), (a, b)


@torch.no_grad()
def kit(net, mark, fun, label):
    OP['mark'] = mark; res = {}; g = np.random.default_rng(7)
    for n in (16, 32):
        arr = dict(none=[], one=[int(g.integers(1, n))], two=sorted(g.choice(n, 2, replace=False).tolist()), three=sorted(g.choice(n, 3, replace=False).tolist()), four=sorted(g.choice(n, 4, replace=False).tolist()), side_by_side=[5, 6])
        rng = np.random.default_rng(999 + n); x, _ = MA.batch(rng, 200, n); A, Bb = x[..., 0].numpy(), x[..., 1].numpy()
        for name, joins in arr.items():
            OP['joins'] = joins; p = (MA.run(net, x, n, [3 * n])[0] > 0).numpy().astype(int)
            s0, s1, ok0, ok1 = predict(A, Bb, joins, fun); hit = (ok0 & (p == s0).all(1)) | (ok1 & (p == s1).all(1)); cons = ok0 | ok1
            q0, q1, k0, k1 = predict(A, Bb, joins, 'pass'); plain = (k0 & (p == q0).all(1)) | (k1 & (p == q1).all(1))
            res[f'n{n}_{name}'] = dict(joins=joins, design=float(hit[cons].mean()) if cons.any() else None, n_consistent=int(cons.sum()), n_two=int((ok0 & ok1).sum()), as_plain=float(plain.mean()), bits=float((p == np.where(ok0[:, None], s0, s1)).mean()))
            r = res[f'n{n}_{name}']; print(f"{label} {mark:6s} rule '{fun}' {n:2d} bits {name:12s} joins {str(joins):18s} as designed {r['design'] if r['design'] is None else round(r['design'], 3)}  (consistent {r['n_consistent']}, two answers {r['n_two']})  as plain loop {r['as_plain']:.2f}", flush=True)
    return res


if __name__ == '__main__':
    if os.environ.get('KIT') == 'plain':
        out = {}
        for ax in (1, 0):
            os.environ['AXIS'] = str(ax); W2.AXIS = ax
            for seed in (1, 2, 3):
                net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/modadd_cyl_loop_D1_A{ax}_s{seed}.pt')['state'])
                for mark in ('half', 'mirror'): out[f'A{ax}_s{seed}_{mark}'] = kit(net, mark, 'not', f'plain loop A{ax} s{seed}')
        json.dump(out, open(f'{HERE}/results/seamfun_kit_plain.json', 'w'), indent=1); sys.exit()
    NAME = f'seamfun_{MARK}_{FUN}_s{W2.SEED}{W2.TAG}'; OP['mark'] = MARK; OP['joins'] = [0]
    torch.manual_seed(W2.SEED); rng = np.random.default_rng(W2.SEED + 100); net = W2.Vol(W2.SEED); opt = torch.optim.Adam(net.parameters(), lr=W2.LR); hist = []; t0 = time.time()
    for step in range(1, W2.STEPS + 1):
        x, y, _ = batch(rng, W2.BATCH, 8, [0], FUN); S = int(rng.integers(16, 25)); l1, l2 = MA.run(net, x, 8, [S, S + 8], noise=W2.NOISE)
        loss = sum(torch.nn.functional.binary_cross_entropy_with_logits(l, y) for l in (l1, l2)) / 2
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 500 == 0 or step == 1:
            acc = float(((l1 > 0).float() == y).all(1).float().mean()); hist.append(dict(step=step, loss=loss.item(), exact=acc)); print(f'{NAME} step {step} loss {loss.item():.4f} exact {acc:.2f} {time.time() - t0:.0f}s', flush=True)
    with torch.no_grad():
        ev = {}
        for n in (8, 16, 32, 64, 128):
            OP['joins'] = [0]; x, y, _ = batch(np.random.default_rng(999 + n), 200, n, [0], FUN); p = (MA.run(net, x, n, [3 * n])[0] > 0).float(); ev[n] = float((p == y).all(1).float().mean())
        print(f'{NAME} one mark at join 0, exact at 8/16/32/64/128 bits: ' + ' '.join(f'{v:.3f}' for v in ev.values()), flush=True)
    kt = kit(net, MARK, FUN, NAME)
    json.dump(dict(name=NAME, mark=MARK, fun=FUN, seed=W2.SEED, steps=W2.STEPS, hist=hist, test=ev, kit=kt, minutes=(time.time() - t0) / 60), open(f'{HERE}/results/{NAME}.json', 'w'), indent=1)
    torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{NAME}.pt')
