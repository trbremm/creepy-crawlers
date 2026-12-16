"""Field parts: a part as a continuous field over its slice, not 16 fixed neurons (log 2026-12-09, "Crack the low-density scaling problem").

The controls (library/lowdens.py, log 1029) found two causes of the ½x failure:
  1. the PORT: a field slice that keeps a random 8 of its 16 even angles writes and reads arrows through an uneven ring (cells lose most here);
  2. IDENTITY: a part's 16 points each have their own learned place and drive, so thinning deletes neurons (all of the chains' loss).
Fixes, both geometric:
  1. field slices always hold n = round(16 m) points at EVEN angles (random rotation per slice): the port's definition at any density;
  2. a FieldPart is a field: place (r, z) and drive (base) are smooth functions of the angle (H Fourier harmonics) on SHEETS rings, and
     every strip samples it afresh: n_sheet = round(16 m / SHEETS) points per sheet at even angles with a random rotation, jittered SIGMA.
     Any density is then a sample of the same part; nothing is deleted, only sampled more coarsely. Links are averaged (w / m).
CloudStrip(slots, m, rng) is a drop-in for port.Strip: slots are FieldParts, old part dicts (thinned as density.DenseStrip: random keep for
m < 1, copies for m >= 1), or None (field slices, always even)."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT
K = PT.K; SIGMA = float(os.environ.get('SIGMA', '0.05'))


class FieldPart(torch.nn.Module):
    def __init__(self, seed, sheets=int(os.environ.get('SHEETS', '1')), H=int(os.environ.get('H', '3'))):
        super().__init__(); g = torch.Generator().manual_seed(seed); s = 0.5; self.L, self.H = sheets, H
        nc = 2 * H + 1
        def c(scale, mean=0.0):
            x = scale * torch.randn(sheets, nc, generator=g); x[:, 0] += mean; return torch.nn.Parameter(x)
        self.rc = c(0.8); self.zc = c(0.8); self.bc = c(0.1)                    # Fourier coefficients (logit r, logit z, base) per sheet
        self.phi = torch.nn.Parameter(2 * math.pi * torch.rand(sheets, generator=g))
        self.B = torch.nn.Parameter(s * torch.randn(4, generator=g)); self.G = torch.nn.Parameter(s * torch.randn(4, generator=g))
        self.A = torch.nn.Parameter(s * torch.randn((), generator=g))

    def basis(self, th):
        cols = [torch.ones_like(th)]
        for k in range(1, self.H + 1): cols += [torch.cos(k * th), torch.sin(k * th)]
        return torch.stack(cols, -1)

    def sample(self, n_total, rng, even=True):
        """-> th, r, z, base [n] for about n_total points (at least 1 per sheet)"""
        ns = max(1, int(round(n_total / self.L))); TH, R, Z, BS = [], [], [], []
        for l in range(self.L):
            off = rng.uniform(0, 2 * math.pi)
            th = (off + 2 * math.pi * torch.arange(ns) / ns) if even else torch.tensor(rng.uniform(0, 2 * math.pi, ns), dtype=torch.float32)
            th = th.float(); Phi = self.basis(th - self.phi[l])
            TH.append(th); R.append(torch.sigmoid(Phi @ self.rc[l]).clamp(0.02, 0.98)); Z.append(torch.sigmoid(Phi @ self.zc[l])); BS.append(Phi @ self.bc[l])
        return torch.cat(TH), torch.cat(R), torch.cat(Z), torch.cat(BS)

    def part(self, detach=False):
        """the strip samples the field itself; detach=True returns a frozen copy"""
        if not detach: return self
        import copy; q = copy.deepcopy(self); q.requires_grad_(False); return q


class CloudStrip:
    def __init__(self, slots, m, rng, sigma=None, rule='avg', loop=False, m_field=None, *, capture=None):
        """m_field: density of the field (port) slices if different from the part slices' m (a diagnosis, log 2026-12-13)"""
        sigma = SIGMA if sigma is None else sigma; S = len(slots); self.S = S
        X, Y, Z, TH, SL, ISF, BASE, A, Bc, Gc, DEN = [], [], [], [], [], [], [], [], [], [], []
        anyp = next(x for x in slots if x is not None); n_even = max(1, int(round(K * (m if m_field is None else m_field))))
        for i, p in enumerate(slots):
            if p is None:
                off = rng.uniform(0, 2 * math.pi); th = (off + 2 * math.pi * torch.arange(n_even) / n_even).float()
                r = torch.full((n_even,), 0.6); z = torch.full((n_even,), 0.5); base = torch.zeros(n_even); a = torch.zeros(()); q2 = anyp
            elif isinstance(p, FieldPart):
                th, r, z, base = p.sample(K * m, rng); a = p.A; q2 = p
            else:
                idx = np.repeat(np.arange(K), int(round(m))) if m >= 1 else np.sort(rng.choice(K, max(1, int(round(m * K))), replace=False))
                it = torch.tensor(idx); th, r, z, base = p['th'][it], p['r'][it], p['z'][it], p['base'][it]; a = p['A']; q2 = p
            n = len(th); jit = torch.tensor(sigma * rng.standard_normal((n, 3)), dtype=torch.float32)
            X.append(r * torch.cos(th) + jit[:, 0]); Y.append(r * torch.sin(th) + jit[:, 1]); Z.append(i + z + jit[:, 2])
            TH.append(th.detach()); SL.append(torch.full((n,), i)); ISF.append(torch.full((n,), p is None)); DEN.append(torch.full((n,), n / K))
            BASE.append(base); A.append(a.reshape(()).expand(n))
            B = q2.B if isinstance(q2, FieldPart) else q2['B']; G = q2.G if isinstance(q2, FieldPart) else q2['G']
            Bc.append(B[None].expand(n, 4)); Gc.append(G[None].expand(n, 4))
        x, y, s = torch.cat(X), torch.cat(Y), torch.cat(Z); self.th, self.sl, self.isf = torch.cat(TH), torch.cat(SL), torch.cat(ISF)
        self.xyz = torch.stack((x, y, s), dim=1)
        self.base, self.A = torch.cat(BASE), torch.cat(A); B, G = torch.cat(Bc), torch.cat(Gc); den = torch.cat(DEN); N = len(x); self.N = N
        dsl = self.sl[:, None] - self.sl[None]
        if loop: dsl = torch.remainder(dsl + S // 2, S) - S // 2
        ok = dsl.abs() <= (1 if (loop and S < 5) else 2); ok.fill_diagonal_(False); I, J = ok.nonzero(as_tuple=True)
        dz = s[J] - s[I]
        if loop: dz = torch.remainder(dz + S / 2, S) - S / 2
        d = torch.sqrt((x[J] - x[I]) ** 2 + (y[J] - y[I]) ** 2 + dz ** 2 + 1e-9)
        win = torch.clamp(1 - (d / PT.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - PT.CENTRES) / PT.BW) ** 2)
        w = (bd * B[I]).sum(1) + (bd * G[I]).sum(1) * dz / d
        if rule == 'avg': w = w / den[J]
        self.W = torch.zeros(N, N).index_put((I, J), w, accumulate=True)
        if capture is not None:
            capture.update(xyz=torch.stack((x,y,s), dim=1).detach().tolist(),
                           B=B.detach().tolist(), G=G.detach().tolist(), density=den.tolist(),
                           centres=PT.CENTRES.tolist(), reach=float(PT.REACH), width=float(PT.BW))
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


def bake(fp, n=None, seed=0):
    """a field part sampled ONCE at 1x (K points at even angles, rotation from seed, no jitter) as an ordinary part dict, so the plain
    port.Strip and the browser's libbug.js run it unchanged (toys run at 1x; log 2026-12-09 integration). Same as a CloudStrip at m = 1
    with SIGMA = 0 and that rotation."""
    th, r, z, base = fp.sample(n or K, np.random.default_rng(seed))
    return dict(r=r.detach().clone(), th=th.detach().clone(), z=z.detach().clone(), B=fp.B.detach().clone(), G=fp.G.detach().clone(),
                A=fp.A.detach().clone(), base=base.detach().clone())


_Plain = PT.Strip


def use(m, rng, sigma=None):
    """route every port.Strip to a CloudStrip at density m (fresh cloud per strip)"""
    PT.Strip = lambda slots, loop=False: CloudStrip(slots, m, rng, sigma, loop=loop)


def plain(): PT.Strip = _Plain


def save(name, fp, meta):
    import lib, json
    torch.save(dict(state=fp.state_dict(), sheets=fp.L, H=fp.H), f'{lib.SHELF}/{name}.pt')
    meta = dict(name=name, runtime='library/fieldpart.py CloudStrip (FieldPart: sampled afresh at any density)', **meta)
    json.dump(meta, open(f'{lib.SHELF}/{name}.json', 'w'), indent=1); return meta


def load(name):
    import lib
    d = torch.load(f'{lib.SHELF}/{name}.pt'); fp = FieldPart(0, d['sheets'], d['H']); fp.load_state_dict(d['state']); fp.requires_grad_(False); return fp
