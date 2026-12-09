"""Why do parts fail at half density? Controls (log 2026-12-09, thread "Crack the low-density scaling problem").

library/density.DenseStrip makes 2x and 3x by COPYING every one of a part's 16 points (each copy jittered), but ½x by KEEPING A RANDOM 8 OF
THE 16. A part's points are not interchangeable: each has its own learned place (r, th, z) and its own drive (base). So 2x keeps every
"neuron" and ½x deletes half of them. Is the ½x failure about density (fewer points to average over) or about identity (missing neurons)?

SampledStrip builds a strip from an explicit sampling plan per slice: which of the 16 identities are present and how many copies of each.
Links are averaged per SENDER slice (w_ij / m_j, m_j = points in j's slice / 16), which is density.DenseStrip's w / m when all slices match.

Plans:  full (16 ids x1)  r8 (random 8 ids)  e8 (every other id in angle order)  r12 (random 12 ids)  x2, x3 (16 ids x2, x3)
        id8x2 (random 8 ids x2: 16 points, 1x density, ½ identities)  id8x6 (3x density, ½ identities)  boot16 (16 draws with replacement)
        f8 (field slices only: 8 at even angles; for field slices every plan keeps even angles if 'even' is in the condition)
Conditions are (part plan, field plan, jitter). See CONDS.
  python library/lowdens.py relay|wave|sum|seek [parts...]  -> library/results/lowdens/<job>.json"""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'bug'), os.path.join(HERE, '..', 'fly')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, lib
K = PT.K


def plan_idx(plan, th, rng):
    """th: the slice's 16 learned angles -> index array (with repeats for copies)"""
    if plan == 'full': return np.arange(K)
    if plan in ('x2', 'x3'): return np.repeat(np.arange(K), int(plan[1]))
    if plan == 'r8': return np.sort(rng.choice(K, 8, replace=False))
    if plan == 'r12': return np.sort(rng.choice(K, 12, replace=False))
    if plan == 'r4': return np.sort(rng.choice(K, 4, replace=False))
    if plan == 'e8':
        o = np.argsort(np.asarray(th) % (2 * math.pi)); return np.sort(o[int(rng.integers(0, 2))::2])
    if plan == 'id8x2': return np.repeat(np.sort(rng.choice(K, 8, replace=False)), 2)
    if plan == 'id8x6': return np.repeat(np.sort(rng.choice(K, 8, replace=False)), 6)
    if plan == 'boot16': return np.sort(rng.choice(K, 16, replace=True))
    if plan.startswith('drop'): return np.delete(np.arange(K), int(plan[4:]))          # drop<k>: lesion of one identity
    raise ValueError(plan)


class SampledStrip:
    def __init__(self, slots, pplan, fplan, sigma, rng, rule='avg'):
        S = len(slots); X, Y, Z, TH, SL, ISF, BASE, A, Bc, Gc, DEN = [], [], [], [], [], [], [], [], [], [], []
        anyp = next(x for x in slots if x is not None); self.S = S
        for i, p in enumerate(slots):
            q = PT.FIELD if p is None else p; idx = plan_idx(fplan if p is None else pplan, q['th'].detach().numpy(), rng)
            n = len(idx); jit = torch.tensor(sigma * rng.standard_normal((n, 3)), dtype=torch.float32); it = torch.tensor(idx)
            r, th, z = q['r'][it], q['th'][it], q['z'][it]
            X.append(r * torch.cos(th) + jit[:, 0]); Y.append(r * torch.sin(th) + jit[:, 1]); Z.append(i + z + jit[:, 2])
            TH.append(th.detach()); SL.append(torch.full((n,), i)); ISF.append(torch.full((n,), p is None)); DEN.append(torch.full((n,), n / K))
            BASE.append(torch.zeros(n) if p is None else p['base'][it]); A.append((torch.zeros(()) if p is None else p['A'].reshape(())).expand(n))
            q2 = anyp if p is None else p; Bc.append(q2['B'][None].expand(n, 4)); Gc.append(q2['G'][None].expand(n, 4))
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Z); self.th, self.sl, self.isf = torch.cat(TH), torch.cat(SL), torch.cat(ISF)
        self.base, self.A = torch.cat(BASE), torch.cat(A); B, G = torch.cat(Bc), torch.cat(Gc); den = torch.cat(DEN); N = len(x); self.N = N
        ok = (self.sl[:, None] - self.sl[None]).abs() <= 2; ok.fill_diagonal_(False); I, J = ok.nonzero(as_tuple=True)
        dz = s[J] - s[I]; d = torch.sqrt((x[J] - x[I]) ** 2 + (y[J] - y[I]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / PT.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - PT.CENTRES) / PT.BW) ** 2)
        w = (bd * B[I]).sum(1) + (bd * G[I]).sum(1) * dz / d
        if rule == 'avg': w = w / den[J]
        self.W = torch.zeros(N, N).index_put((I, J), w, accumulate=True)
        cnt = torch.zeros(S).index_add_(0, self.sl, torch.ones(N))
        self.rd = torch.stack([torch.cos(self.th), torch.sin(self.th)], 1) * (2.0 / cnt[self.sl])[:, None]
        self.fidx = [i for i, p in enumerate(slots) if p is None]; self.fw = torch.zeros(N, len(self.fidx), 2)
        for j, i in enumerate(self.fidx):
            sel = self.sl == i; self.fw[sel, j] = torch.stack([torch.cos(self.th[sel]), torch.sin(self.th[sel])], 1)

    def zeros(self, B): return torch.zeros(B, self.N)

    def step(self, h, fields=None, noise=0.0):
        hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(self.A * h + h @ self.W.T + self.base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        if self.fidx:
            fset = torch.einsum('bfc,nfc->bn', fields, self.fw) if fields is not None else torch.zeros_like(hn)
            hn = torch.where(self.isf[None], fset, hn)
        return hn, self.arrows(hn)

    def arrows(self, h): return torch.zeros(h.shape[0], self.S, 2).index_add_(1, self.sl, h[:, :, None] * self.rd[None])


CONDS = dict(                         # name: (part plan, field plan, jitter)
    m1=('full', 'full', 0.0), m1j=('full', 'full', 0.05), half=('r8', 'r8', 0.05), half_even=('e8', 'e8', 0.05),
    half_part_only=('r8', 'full', 0.05), half_field_only=('full', 'r8', 0.05), ids8_dens1=('id8x2', 'full', 0.05),
    ids8_dens3=('id8x6', 'x3', 0.05), boot16=('boot16', 'full', 0.05), m075=('r12', 'r12', 0.05), m2=('x2', 'x2', 0.05), m3=('x3', 'x3', 0.05),
    half_nojit=('r8', 'r8', 0.0), half_fieldeven=('r8', 'e8', 0.05), fieldeven_only=('full', 'e8', 0.05), parteven_only=('e8', 'full', 0.05))
_Plain = PT.Strip


def use(cond, seed):
    pp, fp, sg = CONDS[cond] if isinstance(cond, str) else cond; rng = np.random.default_rng(seed)
    PT.Strip = lambda slots, loop=False: SampledStrip(slots, pp, fp, sg, rng)


@torch.no_grad()
def score(job, p, cond, sd):
    import school as SC
    if job == 'relay':
        out = {}
        for k, pc, s in (('12', [12], 912), ('24', [24], 924), ('j4_24', [4] * 6, 974)):
            use(cond, sd); r = SC.relay_score(p, pc, np.random.default_rng(s)); out[f'followed_{k}'] = r['followed']; out[f'rmse_{k}'] = round(r['rmse_median'], 4)
        return out
    if job == 'wave':
        out = {}
        for k in ('alone_12', 'alone_24', 'ports_every6_24'):
            use(cond, sd); r = SC.wave_score(p, 'body', *SC.WAVE_TESTS[k]); out[f'followed_{k}'] = r['followed']; out[f'rmse_{k}'] = round(r['rmse_median'], 4)
        return out
    if job == 'sum':
        import sumcell as SU
        out = {}
        for sign in (1.0, -1.0):
            rng = np.random.default_rng(sd + (5 if sign < 0 else 0)); a, b = SU.arrows_seq(128, 300, rng), SU.arrows_seq(128, 300, rng)
            use(cond, sd + 17); st = PT.Strip([None, p, None]); h = st.zeros(128); o = []
            for t in range(300):
                h, ar = st.step(h, torch.stack([a[:, t], sign * b[:, t]], 1)); o.append(ar[:, 1])
            o = torch.stack(o, 1); y = SU.late(a + sign * b)
            out['rmse_' + ('sum' if sign > 0 else 'diff')] = round(float(torch.sqrt(((o - y)[:, 10:] ** 2).sum(-1).mean())), 4)
        return out
    if job == 'seek':
        import seek as SK
        m = lib.meta(NAME); lay, outs = m['port']['slots'], m['port']['out_slices']
        SK.DARK = 0.5; x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1])
        use(cond, sd); out = SC.cell_run(p, lay, outs, x[:, :, None])[..., 0]; yl = torch.cat([y[:, :1], y[:, :-1]], 1)
        return dict(rmse_late1=round(float(torch.sqrt(((out[:, 5:] - yl[:, 5:]) ** 2).mean())), 4))
    raise ValueError(job)


PARTS = dict(relay=['relay_avg_s1', 'relay_avg_s2', 'relay_avg_s3'], wave=['wave_body_avg_s1', 'wave_body_avg_s2', 'wave_body_avg_s3'],
             sum=['sum_avg_s1', 'sum_avg_s2', 'sum_avg_s3'], seek=['seek_v3_avg_s1', 'seek_v3_avg_s2', 'seek_v3_avg_s3'])
NAME = None


def main():
    global NAME
    job = sys.argv[1]; names = sys.argv[2:] or PARTS[job]; rows = []; t0 = time.time(); os.makedirs(f'{HERE}/results/lowdens', exist_ok=True)
    conds = os.environ.get('CONDS', ','.join(CONDS)).split(','); draws = int(os.environ.get('DRAWS', '3'))
    out = f'{HERE}/results/lowdens/{job}{os.environ.get("TAG", "")}.json'
    for name in names:
        NAME = name; p = lib.load(name)
        for c in conds:
            nd = 1 if c == 'm1' else draws
            for dr in range(nd):
                r = dict(part=name, cond=c, draw=dr, **score(job, p, c, 5000 + 97 * dr)); rows.append(r); print(json.dumps(r), f'{time.time() - t0:.0f}s', flush=True)
            json.dump(dict(job=job, conds={c: CONDS[c] for c in conds}, rows=rows), open(out, 'w'), indent=1)
    PT.Strip = _Plain; print('wrote', out)


if __name__ == '__main__':
    main()
