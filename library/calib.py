"""Calibration without retraining (log 2026-12-09, thread "Recalibrate shelf parts without retraining").

A shelf part is a learned local rule over a point cloud. When the cloud changes (another density, jittered points, fewer points per ring) the
rule is the same but what each point HEARS and what the port READS change. The averaging rule (links / m) fixes the mean; these calibrations
fix the rest from geometry alone, with no gradient and no new weights:

  'deg'  degree normalization: each listener's links are scaled by (its window mass in the exact 1x part) / (its window mass now), so every
         point hears as much as it did in school, not only on average (the random-walk normalization D_ref D^-1 of the link graph).
  'ring' ring-mode port: the arrow is read (and the field written) by projecting a slice's activity onto its ring's low Fourier modes
         (1, cos, sin, cos 2, sin 2) fitted to the points that exist, then applying the 1x read-out to that fitted pattern. At 1x and at
         exact copies it is the trained read-out; at ½x it stops the missing points from tilting and shortening the arrow.
  'spec' spectral gain: one scalar g on all links, so that the link matrix among the part's own points has the spectral radius (leading
         eigenvalue) of the exact 1x part. (Matching the radius of the full one-tick Jacobian at rest was tried first: it is not monotone in
         g, because the rest state moves with g.)
  'probe' the SLEEP PROBE (owner 12-09: "like the brain tidying up connections during sleep"): offline, no task, no teacher, one read-out
         scalar ('probeg': one link scalar) set so the part's arrows in this cloud match its own exact-1x arrows on random held inputs.
         The homeostatic rescaling (synaptic scaling) idea. See probe().
  Modes combine with '+', e.g. 'deg+ring'. Mode 'avg' is the plain averaged strip (library/density.DenseStrip, norm=True).

  python library/calib.py relay      -> library/results/calib/relay.json   (relay_avg_s1..3, chains of 12 and 24, joins every 4)
  python library/calib.py wave       -> .../wave.json                       (wave_body_avg_s1..3)
  python library/calib.py sum        -> .../sum.json                        (arrow adder sum_avg_s1..3, sum and difference)
Densities MS (default 0.5,0.75,1,2,3), jitter 0.05 off 1x, DRAWS (default 3) independent clouds per setting, same clouds for every mode."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'bug'), os.path.join(HERE, '..', 'fly')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, density as DN, lib
DN.KEEP_HEAR = False
K = PT.K


def _key(slots):
    # content key (object ids are reused after garbage collection, which first gave stale references)
    return tuple(None if p is None else hash(tuple(round(float(v), 6) for k in ('r', 'th', 'z', 'B', 'G', 'A', 'base') for v in p[k].reshape(-1))) for p in slots)


def _ring_basis(th, nh):
    cols = [torch.ones_like(th)]
    for k in range(1, nh + 1): cols += [torch.cos(k * th), torch.sin(k * th)]
    return torch.stack(cols, 1)


class CalibStrip:
    """drop-in for port.Strip / density.DenseStrip: slots (part dicts or None for field slices), density m, rng, mode string."""
    def __init__(self, slots, m, rng, mode='avg', sigma=None, loop=False):
        assert not loop, 'open strips only'
        modes = set(mode.split('+')); sigma = DN.SIGMA if sigma is None else sigma; S = len(slots); self.S = S; self.mode = mode
        X, Y, Z, TH, SL, IDX, ISF, BASE, A, Bc, Gc = [], [], [], [], [], [], [], [], [], [], []
        anyp = next(x for x in slots if x is not None)
        for i, p in enumerate(slots):
            q = PT.FIELD if p is None else p
            if m >= 1: idx = np.repeat(np.arange(K), int(round(m)))
            else: idx = np.sort(rng.choice(K, max(1, int(round(m * K))), replace=False))
            jit = torch.tensor(sigma * rng.standard_normal((len(idx), 3)) if (m != 1 or DN.JIT1) else np.zeros((len(idx), 3)), dtype=torch.float32)
            it = torch.tensor(idx); r, th, z = q['r'][it], q['th'][it], q['z'][it]
            if p is None and m < 1 and DN.EVEN_FIELD: n = len(it); th = (float(rng.uniform(0, 2 * math.pi)) + 2 * math.pi * torch.arange(n) / n).float()
            X.append(r * torch.cos(th) + jit[:, 0]); Y.append(r * torch.sin(th) + jit[:, 1]); Z.append(i + z + jit[:, 2])
            TH.append(th.detach()); SL.append(torch.full((len(it),), i)); IDX.append(it); ISF.append(torch.full((len(it),), p is None))
            BASE.append(torch.zeros(len(it)) if p is None else p['base'][it]); A.append((torch.zeros(()) if p is None else p['A'].reshape(())).expand(len(it)))
            q2 = anyp if p is None else p; Bc.append(q2['B'][None].expand(len(it), 4)); Gc.append(q2['G'][None].expand(len(it), 4))
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Z); self.th, self.sl, self.idx = torch.cat(TH), torch.cat(SL), torch.cat(IDX)
        self.isf = torch.cat(ISF); self.base, self.A = torch.cat(BASE), torch.cat(A); B, G = torch.cat(Bc), torch.cat(Gc); N = len(x); self.N = N
        W, mass = self._links(x, y, s, self.sl, B, G); self._mass = mass
        if 'deg' in modes:
            ref = self._ref_mass(slots)                                   # [S, K] window mass of every point in the exact 1x part
            scale = ref[self.sl, self.idx] / mass.clamp(min=1e-6)
            W = W * scale[:, None]
        elif mode != 'sum':
            W = W / m
        self.W = W
        # port: read-out and field write
        cnt = torch.zeros(S).index_add_(0, self.sl, torch.ones(N))
        self.rd = torch.stack([torch.cos(self.th), torch.sin(self.th)], 1) * (2.0 / cnt[self.sl])[:, None]
        self.fidx = [i for i, p in enumerate(slots) if p is None]
        self.fw = torch.zeros(N, len(self.fidx), 2)
        for j, i in enumerate(self.fidx):
            sel = self.sl == i; self.fw[sel, j] = torch.stack([torch.cos(self.th[sel]), torch.sin(self.th[sel])], 1)
        if 'ring' in modes:
            for i in range(S):
                sel = (self.sl == i).nonzero().squeeze(1); n = len(sel); nh = 2 if n >= 6 else 1
                if n < 2 * nh + 1: continue
                q = PT.FIELD if slots[i] is None else slots[i]; th0 = q['th'].detach()
                R1 = torch.stack([torch.cos(th0), torch.sin(th0)], 0) * (2.0 / K)              # trained read-out [2, K]
                Phi_full = _ring_basis(th0, nh); Phi = _ring_basis(self.th[sel], nh)
                self.rd[sel] = (R1 @ Phi_full @ torch.linalg.pinv(Phi)).T
        if 'spec' in modes:
            g = self._spec_gain(slots)
            self.W = self.W * g; self.g = g
        if 'probe' in modes or 'probeg' in modes: self._probe(slots, 'g' if 'probeg' in modes else 'o')
        for t in modes:                                                   # oracle sweeps: 'g1.1' scales all links, 'o0.9' scales the read-out
            if t[0] == 'g' and t[1:2].isdigit(): self.W = self.W * float(t[1:])
            if t[0] == 'o' and t[1:2].isdigit(): self.rd = self.rd * float(t[1:])

    @staticmethod
    def _links(x, y, s, sl, B, G):
        ok = (sl[:, None] - sl[None]).abs() <= 2; ok.fill_diagonal_(False); I, J = ok.nonzero(as_tuple=True)
        dz = s[J] - s[I]; d = torch.sqrt((x[J] - x[I]) ** 2 + (y[J] - y[I]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / PT.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - PT.CENTRES) / PT.BW) ** 2)
        w = (bd * B[I]).sum(1) + (bd * G[I]).sum(1) * dz / d; N = len(x)
        W = torch.zeros(N, N).index_put((I, J), w, accumulate=True)
        mass = torch.zeros(N).index_add_(0, I, win)
        return W, mass

    _REF = {}

    def _ref_mass(self, slots):
        key = _key(slots)
        if key not in self._REF:
            j = DN.JIT1; DN.JIT1 = 0; r = CalibStrip(slots, 1.0, np.random.default_rng(0), 'sum', sigma=0.0); DN.JIT1 = j
            X = torch.zeros(len(slots), K); X[r.sl, r.idx] = r._mass
            self._REF[key] = X
        return self._REF[key]

    def _rest_jac_radius(self):
        h = torch.zeros(1, self.N)
        for _ in range(200): h, _ = self.step(h, torch.zeros(1, len(self.fidx), 2) if self.fidx else None)
        h = h[0]; pre = self.A * h + self.W @ h + self.base; d = 1 - torch.tanh(pre) ** 2
        Jm = (1 - PT.ALPHA) * torch.eye(self.N) + PT.ALPHA * d[:, None] * (torch.diag(self.A) + self.W)
        keep = ~self.isf; Jm = Jm[keep][:, keep]
        return float(torch.linalg.eigvals(Jm).abs().max())

    def _w_radius(self):
        keep = ~self.isf; return float(torch.linalg.eigvals(self.W[keep][:, keep]).abs().max())

    def _spec_gain(self, slots):
        key = ('spec',) + _key(slots)
        if key not in self._REF:
            j = DN.JIT1; DN.JIT1 = 0; r = CalibStrip(slots, 1.0, np.random.default_rng(0), 'avg', sigma=0.0); DN.JIT1 = j
            self._REF[key] = r._w_radius()
        return self._REF[key] / self._w_radius()

    def _probe(self, slots, knob): self.g = probe(self, slots, knob)

    def zeros(self, B): return torch.zeros(B, self.N)

    def step(self, h, fields=None, noise=0.0):
        hn = (1 - PT.ALPHA) * h + PT.ALPHA * torch.tanh(self.A * h + h @ self.W.T + self.base)
        if noise: hn = hn + noise * torch.randn_like(hn)
        if self.fidx:
            fset = torch.einsum('bfc,nfc->bn', fields, self.fw) if fields is not None else torch.zeros_like(hn)
            hn = torch.where(self.isf[None], fset, hn)
        return hn, self.arrows(hn)

    def arrows(self, h):
        return torch.zeros(h.shape[0], self.S, 2).index_add_(1, self.sl, h[:, :, None] * self.rd[None])




@torch.no_grad()
def probe(st, slots, knob='o', B=48, T=120):
    """self-calibration against the part's own exact 1x response (no task, no teacher): drive every field slice with the same random held
    arrows in this cloud (strip st: CalibStrip or density.DenseStrip) and in the exact 1x cloud, and set the one scalar (read-out gain 'o' or
    link gain 'g') that makes the part slices' arrows match best (21 values, 0.75-1.35). Changes st in place; returns the scalar."""
    import sumcell as SU
    if not st.fidx: return 1.0
    rng = np.random.default_rng(31337); F = torch.stack([SU.arrows_seq(B, T, rng) for _ in st.fidx], 2)
    j = DN.JIT1; DN.JIT1 = 0; ref = CalibStrip(slots, 1.0, np.random.default_rng(0), 'avg', sigma=0.0); DN.JIT1 = j
    keep = [i for i in range(st.S) if i not in st.fidx]
    def run(s):
        h = s.zeros(B); out = []
        for t in range(T): h, ar = s.step(h, F[:, t]); out.append(ar[:, keep])
        return torch.stack(out, 1)[:, 10:]
    y = run(ref); W0, rd0 = st.W.clone(), st.rd.clone(); best = (1e9, 1.0)
    for v in sorted(set(np.exp(np.linspace(np.log(0.75), np.log(1.35), 21)).tolist() + [1.0])):     # 1.0 itself is a candidate
        if knob == 'g': st.W = W0 * v
        else: st.rd = rd0 * v
        e = float(((run(st) - y) ** 2).mean()); best = min(best, (e, float(v)))
    st.W, st.rd = W0, rd0
    if knob == 'g': st.W = W0 * best[1]
    else: st.rd = rd0 * best[1]
    return best[1]


# ---------------------------------------------------------------- evaluation against the averaged strip (no retraining anywhere)
MODES = os.environ.get('MODES', 'avg,deg,ring,spec,deg+ring,deg+ring+spec').split(',')
MSL = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]; DRAWS = int(os.environ.get('DRAWS', '3'))
_Plain = PT.Strip


def use(m, mode, seed):
    rng = np.random.default_rng(seed)
    PT.Strip = lambda slots, loop=False: CalibStrip(slots, m, rng, mode)


@torch.no_grad()
def score(job, name, m, mode, draw):
    import school as SC
    p = lib.load(name); sd = 7000 + 100 * draw + int(10 * m)
    if job == 'relay':
        out = {}
        for k, pc, s in (('12', [12], 912), ('24', [24], 924), ('j4_24', [4] * 6, 974)):
            use(m, mode, sd); r = SC.relay_score(p, pc, np.random.default_rng(s)); out[f'followed_{k}'] = r['followed']; out[f'rmse_{k}'] = round(r['rmse_median'], 4)
        return out
    if job == 'wave':
        out = {}
        for k in ('alone_12', 'alone_24', 'ports_every6_24'):
            use(m, mode, sd); r = SC.wave_score(p, 'body', *SC.WAVE_TESTS[k]); out[f'followed_{k}'] = r['followed']; out[f'amp_{k}'] = r['amp_tail']; out[f'rmse_{k}'] = round(r['rmse_median'], 4)
        return out
    if job == 'sum':
        import sumcell as SU
        out = {}
        for sign in (1.0, -1.0):
            rng = np.random.default_rng(sd + (5 if sign < 0 else 0)); a, b = SU.arrows_seq(128, 300, rng), SU.arrows_seq(128, 300, rng)
            st = CalibStrip([None, p, None], m, rng, mode); h = st.zeros(128); o = []
            for t in range(300):
                h, ar = st.step(h, torch.stack([a[:, t], sign * b[:, t]], 1)); o.append(ar[:, 1])
            o = torch.stack(o, 1); y = SU.late(a + sign * b)
            out['rmse_' + ('sum' if sign > 0 else 'diff')] = round(float(torch.sqrt(((o - y)[:, 10:] ** 2).sum(-1).mean())), 4)
        return out
    raise ValueError(job)


PARTS = dict(relay=['relay_avg_s1', 'relay_avg_s2', 'relay_avg_s3'], wave=['wave_body_avg_s1', 'wave_body_avg_s2', 'wave_body_avg_s3'],
             sum=['sum_avg_s1', 'sum_avg_s2', 'sum_avg_s3'])


def main():
    job = sys.argv[1]; names = sys.argv[2:] or PARTS[job]; rows = []; t0 = time.time(); os.makedirs(f'{HERE}/results/calib', exist_ok=True)
    out = f'{HERE}/results/calib/{job}{os.environ.get("TAG", "")}.json'
    for name in names:
        for m in MSL:
            for draw in range(DRAWS if m != 1 else 1):
                for mode in MODES:
                    r = dict(part=name, m=m, draw=draw, mode=mode, **score(job, name, m, mode, draw)); rows.append(r)
                    print(json.dumps(r), f'{time.time() - t0:.0f}s', flush=True)
                json.dump(dict(job=job, sigma=DN.SIGMA, rows=rows), open(out, 'w'), indent=1)
    PT.Strip = _Plain; print('wrote', out)


if __name__ == '__main__':
    main()
