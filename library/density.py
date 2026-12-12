"""Density sweep of shelf parts (normalization audit, LOG 2026-12-08 14:52). Does a part still work when its volume holds more (or fewer)
points per unit length, with no retraining? And does dividing the links by the density (a mean over neighbours instead of a sum) rescue it?

The same strip as library/port.py, but every point is replaced by m copies jittered by SIGMA (m = 2, 3), or a random share m of the points is
kept (m < 1). Copies keep the part's base drive and self term. Field slices are densified the same way and set by their copies' slot angles;
arrows are read as (2 / points in the slice) sum h (cos th, sin th). Arms: raw (links summed as trained) and norm (every link divided by m).
At m = 1 both arms are the trained rule exactly.
  MS=0.5,0.75,1,2,3 python library/density.py   -> library/results/density_sweep.json (relay_s1..3, seek_v3_s1..3; 2 jitter draws)
  Controls: SIGMA=0 MS=2,3 TAG=_sigma0 (exact copies: only the copies' links to each other differ); JIT1=1 MS=1 TAG=_jitter (jitter, no copies)"""
import os, sys, json, math, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib
for p in (os.path.join(HERE, '..', 'bug'),):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
K, SIGMA = PT.K, float(os.environ.get('SIGMA', '0.05')); JIT1 = int(os.environ.get('JIT1', '0')); KEEP_HEAR = True
EVEN_FIELD = int(os.environ.get('EVEN_FIELD', '1'))   # 0: the old random-keep field slices below 1x (before log 2026-12-09)   # JIT1=1: jitter at m = 1 too (control)


class DenseStrip:
    """differentiable in the part's tensors (positions, curves, drive), so it can also school a part (library/density_school.py)"""
    def __init__(self, slots, m, norm, rng, sigma=None, loop=False):
        """loop=True closes the strip into a ring (as port.Strip(loop=True)): slice distances wrap round S"""
        sigma = SIGMA if sigma is None else sigma; S = len(slots); X, Y, Sx, TH, BASE, A, SL, ISF, Bc, Gc = [], [], [], [], [], [], [], [], [], []
        anyp = next(x for x in slots if x is not None)
        for i, p in enumerate(slots):
            q = PT.FIELD if p is None else p
            if m >= 1: idx = np.repeat(np.arange(K), int(round(m)))
            else: idx = np.sort(rng.choice(K, max(1, int(round(m * K))), replace=False))
            jit = torch.tensor(sigma * rng.standard_normal((len(idx), 3)) if (m != 1 or JIT1) else np.zeros((len(idx), 3)), dtype=torch.float32)
            idx = torch.tensor(idx); r, th, z = q['r'][idx], q['th'][idx], q['z'][idx]
            if p is None and m < 1 and EVEN_FIELD:      # a field slice is a ring at EVEN angles at any density (log 2026-12-09 1039: random gaps tilt the arrow)
                n = len(idx); th = (float(rng.uniform(0, 2 * math.pi)) + 2 * math.pi * torch.arange(n) / n).float()
            X.append(r * torch.cos(th) + jit[:, 0]); Y.append(r * torch.sin(th) + jit[:, 1]); Sx.append(i + z + jit[:, 2])
            TH.append(th.detach()); SL.append(torch.full((len(idx),), i)); ISF.append(torch.full((len(idx),), p is None))
            BASE.append(torch.zeros(len(idx)) if p is None else p['base'][idx]); A.append((torch.zeros(()) if p is None else p['A'].reshape(())).expand(len(idx)))
            q2 = anyp if p is None else p; Bc.append(q2['B'][None].expand(len(idx), 4)); Gc.append(q2['G'][None].expand(len(idx), 4))
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Sx); self.th, self.base, self.A, self.sl = torch.cat(TH), torch.cat(BASE), torch.cat(A), torch.cat(SL)
        self.isf = torch.cat(ISF); B, G = torch.cat(Bc), torch.cat(Gc); N = len(x); self.N, self.S = N, S
        dsl = self.sl[:, None] - self.sl[None]
        if loop: dsl = torch.remainder(dsl + S // 2, S) - S // 2           # a ring (as port.Strip(loop=True)): slices wrap round
        ok = dsl.abs() <= (1 if (loop and S < 5) else 2); ok.fill_diagonal_(False); I, J = ok.nonzero(as_tuple=True)   # S < 5: no +-2 (port._pairs)
        dz = s[J] - s[I]
        if loop: dz = torch.remainder(dz + S / 2, S) - S / 2
        d = torch.sqrt((x[J] - x[I]) ** 2 + (y[J] - y[I]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / PT.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - PT.CENTRES) / PT.BW) ** 2)
        w = (bd * B[I]).sum(1) + (bd * G[I]).sum(1) * dz / d
        if norm: w = w / m
        self.W = torch.zeros(N, N).index_put((I, J), w, accumulate=True)
        cnt = torch.zeros(S).index_add_(0, self.sl, torch.ones(N))
        self.rd = torch.stack([torch.cos(self.th), torch.sin(self.th)], 1) * (2.0 / cnt[self.sl])[:, None]
        self.fidx = [i for i, p in enumerate(slots) if p is None]
        self.fw = torch.zeros(N, len(self.fidx), 2)
        for j, i in enumerate(self.fidx):
            sel = self.sl == i; self.fw[sel, j] = torch.stack([torch.cos(self.th[sel]), torch.sin(self.th[sel])], 1)
        self.hear = []                       # mean |W h| per point, for the loudness report
        self.cal = 1.0
        if os.environ.get('CALIB') and norm and not any(torch.is_tensor(v) and v.requires_grad for v in anyp.values()):
            import calib                     # CALIB=probe (or probeg): library/calib.py self-calibration, no retraining (log 2026-12-09)
            self.cal = calib.probe(self, slots, 'g' if os.environ['CALIB'] == 'probeg' else 'o')

    def zeros(self, B): return torch.zeros(B, self.N)

    def _next_state(self, h, fields=None, noise=0.0):
        drive = h @ self.W.T
        if KEEP_HEAR: self.hear.append(float(drive.detach()[:, ~self.isf].abs().mean()))
        hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(self.A * h + drive + self.base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        if self.fidx:
            fset = torch.einsum('bfc,nfc->bn', fields, self.fw) if fields is not None else torch.zeros_like(hn)
            hn = torch.where(self.isf[None], fset, hn)
        return hn

    def step(self, h, fields=None, noise=0.0):
        hn = self._next_state(h, fields, noise)
        return hn, self.arrows(hn)

    def step_budgeted(self, h, fields, reserve, *, capacity, recharge, awake=True):
        """One reserve per batch row for this volume. Return state, arrows and remaining reserve.

        Units are normalized activity per tick. Passive decay is free. Active drive costs
        its mean absolute contribution across the volume's own points. External field
        writes are paid by the sender. Standby admits field writes and suppresses drive.
        """
        if not (math.isfinite(capacity) and capacity > 0 and math.isfinite(recharge) and recharge >= 0):
            raise ValueError("capacity must be finite and positive; recharge finite and nonnegative")
        if reserve.shape != (h.shape[0],) or not torch.all((reserve >= 0) & (reserve <= capacity)):
            raise ValueError("supply one reserve in [0, capacity] per batch row")
        available = (reserve + recharge).clamp(max=capacity)
        candidate = self._next_state(h, fields)
        passive = (1 - PT.ALPHA) * h
        if awake:
            demand = (candidate[:, ~self.isf] - passive[:, ~self.isf]).abs().mean(dim=1)
            limited = demand > available
            gain = available / torch.where(limited, demand, torch.ones_like(demand))
            limited_state = passive + gain[:, None] * (candidate - passive)
            result = torch.where(limited[:, None] & ~self.isf, limited_state, candidate)
            remaining = available - torch.minimum(available, demand)
        else:
            result = torch.where(self.isf, candidate, passive)
            remaining = available
        return result, self.arrows(result), remaining

    def arrows(self, h):
        return torch.zeros(h.shape[0], self.S, 2).index_add_(1, self.sl, h[:, :, None] * self.rd[None])


@torch.no_grad()
def relay(p, n, m, norm, rng, B=64):
    from cord import line
    import school as SC
    kinds = ['F'] + ['P'] * n; st = DenseStrip([None if k == 'F' else p for k in kinds], m, norm, rng)
    T = len(kinds) + SC.WARM + 120; x = line(B, T, np.random.default_rng(900 + n)); h = torch.zeros(B, st.N); out = []
    for t in range(T):
        h, ar = st.step(h, torch.stack([x[:, t], torch.zeros(B)], 1)[:, None]); out.append(ar[..., 0])
    out = torch.stack(out, 1); Y, mk = SC.chain_design(x, kinds)
    rmse = torch.sqrt((((out - Y) ** 2) * mk[None]).sum((0, 1)) / (mk.sum(0) * B))[1:]
    return dict(followed=float((rmse < SC.TOL).float().mean()), rmse_median=float(rmse.median()), rmse_tail=float(rmse[-1]), hear=float(np.mean(st.hear)))


@torch.no_grad()
def seek(p, lay, outs, m, norm, rng):
    import seek as SK
    SK.DARK = 0.5; x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1])
    st = DenseStrip([None if s == 'F' else p for s in lay], m, norm, rng); h = torch.zeros(256, st.N); out = []
    for t in range(400):
        h, ar = st.step(h, x[:, t][:, None]); out.append(ar[:, outs, 0])
    out = torch.stack(out, 1)[..., 0]; yl = torch.cat([y[:, :1], y[:, :-1]], 1)
    return dict(rmse_late1=float(torch.sqrt(((out[:, 5:] - yl[:, 5:]) ** 2).mean())), sign=float(((out[:, 5:] > 0) == (y[:, 5:] > 0)).float().mean()),
                hear=float(np.mean(st.hear)))


def main():
    MS = [float(v) for v in os.environ.get('MS', '0.5,1,2,3').split(',')]; DRAWS = int(os.environ.get('DRAWS', '2')); res = []; t0 = time.time()
    for name in os.environ.get('PARTS', 'relay_s1,relay_s2,relay_s3,seek_v3_s1,seek_v3_s2,seek_v3_s3').split(','):
        p = lib.load(name); meta = lib.meta(name)
        for m in MS:
            for norm in ((False,) if m == 1 else (False, True)):
                for dr in range(DRAWS if (m != 1 or JIT1) else 1):
                    rng = np.random.default_rng(1000 * dr + int(10 * m))
                    if meta['job'] == 'relay':
                        sc = dict(n12=relay(p, 12, m, norm, rng), n24=relay(p, 24, m, norm, np.random.default_rng(1000 * dr + int(10 * m) + 1)))
                    else:
                        sc = seek(p, meta['port']['slots'], meta['port']['out_slices'], m, norm, rng)
                    row = dict(part=name, m=m, arm='norm' if norm else 'raw', draw=dr, **sc); res.append(row)
                    print(json.dumps(row), f'{time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); out = f'{HERE}/results/density_sweep{os.environ.get("TAG", "")}.json'
    json.dump(dict(sigma=SIGMA, rows=res), open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
