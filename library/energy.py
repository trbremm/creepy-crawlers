"""Energy balance of assembled creatures (log 2026-12-09, thread "Analyze energy balance in assembled creatures").

Every volume in this project runs the same update, h' = (1 - a) h + a tanh(A h + W h + drive), a = 0.5 (port.Strip, density.DenseStrip,
fieldpart.CloudStrip, bug/vol.Ribbon, vision/stack.Stack). Field points (port inputs) are set from outside and are not part of the state.
That one form lets one kit measure any part inside any creature, from recorded states alone (no access to the part's input wiring):

  budget     per volume: mean |h|, energy mean h^2, share of points SATURATED (|tanh| > .95: the point no longer passes small changes)
             and SILENT (|h| < .02), from the states the creature visits.  Per port: arrow length (median, 95th percentile).
  spectrum   per volume: the Jacobian of its own update at visited states, J = (1 - a) I + a diag(1 - t^2) (diag A + W) on the
             non-field points, t = tanh(...) recovered from two consecutive states. Spectral radius rho: < 1 settles, the settling time is
             tau = -1 / ln rho ticks; >= 1 holds or runs away (a latch). The whole composite's loops close through the body, so the
             joined system is measured by twin runs (below), not by a matrix.
  dcgain     for field-port cells (DenseStrip / CloudStrip): the local DC gain from each input arrow to the output arrow,
             G = R (I - J)^-1 a D W_nf F (2 x 2 per input). A perfect adder has G = I for both inputs: |G| < 1 a join loses signal
             ("cold"), > 1 amplifies ("hot").
  info       Gaussian mutual information (bits) between two vector signals at the best lag (canonical correlations), and Gaussian
             transfer entropy (Granger) from one port to the next.
  twin       closed loop: copy the whole creature and its world, nudge one port by delta for one tick, run both copies, and follow
             |difference| at every port: gain of each join through the body, latency, and how fast the loop forgets (half-life).
Nothing here trains anything."""
import math, copy
import numpy as np, torch

ALPHA = 0.5
SAT, SIL = 0.95, 0.02


class VolView:
    """a volume inside a creature: W [N, N], A (scalar or [N]), isf [N] bool (field points) or None, get_h() -> [B, N] (current state)"""
    def __init__(self, name, W, A, isf, get_h, fw=None, rd=None, sl=None, out_slice=None):
        self.name, self.W, self.isf, self.get_h = name, W, isf, get_h
        N = W.shape[0]; A = torch.as_tensor(A, dtype=torch.float32); self.A = A.expand(N) if A.dim() == 0 else A
        self.fw, self.rd, self.sl, self.out_slice = fw, rd, sl, out_slice
        self.nf = torch.ones(N, dtype=torch.bool) if isf is None else ~isf


def tanh_of(h0, h1, nf):
    """the tanh term of the update recovered from two consecutive states (non-field points)"""
    return ((h1[..., nf] - (1 - ALPHA) * h0[..., nf]) / ALPHA).clamp(-1, 1)


def jacobian(v, h0, h1):
    """J on the non-field points at the step h0 -> h1 (one batch row)"""
    nf = v.nf; t = tanh_of(h0, h1, nf); M = v.W[nf][:, nf] + torch.diag(v.A[nf])
    return (1 - ALPHA) * torch.eye(int(nf.sum())) + ALPHA * (1 - t ** 2)[:, None] * M, t


def spectral_radius(J):
    ev = torch.linalg.eigvals(J.double()); return float(ev.abs().max())


def dc_gain(v, h0, h1):
    """local DC gain [nfield, 2, 2] from each field input arrow to the out slice's arrow (field-port cells only)"""
    J, t = jacobian(v, h0, h1); nf = v.nf; n = int(nf.sum())
    Wnf = v.W[nf][:, v.isf]                                              # field points -> state points
    F = v.fw[v.isf]                                                      # [nfieldpts, nfield, 2]: arrow -> field point state
    Bm = ALPHA * (1 - t ** 2)[:, None] * Wnf                             # d state / d field point
    X = torch.linalg.solve((torch.eye(n) - J).double(), Bm.double()).float()   # (I - J)^-1 B
    R = v.rd[nf] * (v.sl[nf] == v.out_slice).float()[:, None]           # [n, 2] read-out of the out slice
    return torch.einsum('nc,nm,mfd->fcd', R, X, F)                       # [nfield, out comp, in comp]


class Recorder:
    """record port signals and volume states of a running creature, tick by tick. ports: dict name -> array; vols: list of VolView.
    Keeps per-volume stats every tick, and the full state pair every `keep` ticks (for spectra)."""
    def __init__(self, vols, keep=50):
        self.vols, self.keep, self.t = vols, keep, 0; self.prev = {}; self.ports = {}; self.stats = {v.name: [] for v in vols}; self.pairs = {v.name: [] for v in vols}

    def tick(self, ports):
        for k, x in ports.items(): self.ports.setdefault(k, []).append(np.asarray(x, dtype=float).copy())
        for v in self.vols:
            h = v.get_h().detach().reshape(-1, v.W.shape[0]).clone(); h0 = self.prev.get(v.name)
            if h0 is not None and h0.shape == h.shape:
                t = tanh_of(h0, h, v.nf); hn = h[:, v.nf]
                self.stats[v.name].append((float(hn.abs().mean()), float((hn ** 2).mean()), float((t.abs() > SAT).float().mean()), float((hn.abs() < SIL).float().mean())))
                if self.t % self.keep == 0: self.pairs[v.name].append((h0, h))
            self.prev[v.name] = h
        self.t += 1

    def arrays(self): return {k: np.array(v) for k, v in self.ports.items()}


def budget(rec):
    out = {}
    for v in rec.vols:
        s = np.array(rec.stats[v.name]) if rec.stats[v.name] else np.zeros((1, 4))
        out[v.name] = dict(mean_abs=round(float(s[:, 0].mean()), 4), energy=round(float(s[:, 1].mean()), 4), saturated=round(float(s[:, 2].mean()), 4),
                           silent=round(float(s[:, 3].mean()), 4), n=int(v.nf.sum()))
    return out


def port_budget(P, skip=0):
    out = {}
    for k, x in P.items():
        x = x[skip:]
        if x.ndim == 1: L = np.abs(x)
        else: L = np.linalg.norm(x.reshape(len(x), -1), axis=1) if x.shape[-1] == 2 else np.abs(x).max(-1)
        out[k] = dict(median=round(float(np.median(L)), 4), p95=round(float(np.percentile(L, 95)), 4), rms=round(float(np.sqrt((L ** 2).mean())), 4))
    return out


def spectra(rec, max_pairs=20):
    out = {}
    for v in rec.vols:
        rho, gains = [], []
        for h0, h1 in rec.pairs[v.name][:max_pairs]:
            for b in range(h0.shape[0]):
                J, _ = jacobian(v, h0[b], h1[b]); rho.append(spectral_radius(J))
                if v.fw is not None and v.isf is not None and v.isf.any():
                    G = dc_gain(v, h0[b], h1[b]); gains.append(G.numpy())
        if not rho: continue
        r = np.array(rho); tau = np.where(r < 1, -1 / np.log(np.clip(r, 1e-9, 1 - 1e-9)), np.inf)
        d = dict(rho_median=round(float(np.median(r)), 4), rho_max=round(float(r.max()), 4), tau_median=round(float(np.median(tau)), 2), pairs=len(r))
        if gains:
            g = np.array(gains)                                          # [pairs, nfield, 2, 2]
            d['dc_gain'] = [dict(diag=round(float(np.mean([np.trace(x[f]) / 2 for x in g])), 4), cross=round(float(np.mean([abs(x[f][0, 1]) + abs(x[f][1, 0]) for x in g]) / 2), 4))
                            for f in range(g.shape[1])]
        out[v.name] = d
    return out


# ------------------------------------------------------------------ information flow
def _cov(X): X = X - X.mean(0); return X.T @ X / max(1, len(X) - 1)


def gauss_mi(x, y):
    """Gaussian mutual information (bits) between x [T, p] and y [T, q]"""
    x = np.asarray(x, float).reshape(len(x), -1); y = np.asarray(y, float).reshape(len(y), -1)
    Z = np.concatenate([x, y], 1); C = _cov(Z) + 1e-9 * np.eye(Z.shape[1]); p = x.shape[1]
    s = np.linalg.slogdet(C[:p, :p])[1] + np.linalg.slogdet(C[p:, p:])[1] - np.linalg.slogdet(C)[1]
    return max(0.0, 0.5 * s / math.log(2))


def best_lag_mi(x, y, lags=range(0, 40)):
    """MI of y(t) with x(t - lag), best lag"""
    best = (0.0, 0)
    for L in lags:
        if L >= len(x) - 10: break
        mi = gauss_mi(x[:len(x) - L], y[L:])
        if mi > best[0]: best = (mi, L)
    return dict(bits=round(best[0], 4), lag=best[1])


def gauss_te(x, y, k=2, lag=1):
    """Gaussian transfer entropy x -> y (bits per tick): how much x's past (lag .. lag+k-1) adds to predicting y(t) beyond y's own past k"""
    x = np.asarray(x, float).reshape(len(x), -1); y = np.asarray(y, float).reshape(len(y), -1); T = len(y); s = max(k, lag + k - 1)
    Yt = y[s:]; Yp = np.concatenate([y[s - j:T - j] for j in range(1, k + 1)], 1); Xp = np.concatenate([x[s - lag - j + 1:T - lag - j + 1] for j in range(k)], 1)

    def resid_logdet(Y, Z):
        Z1 = np.concatenate([Z, np.ones((len(Z), 1))], 1); B = np.linalg.lstsq(Z1, Y, rcond=None)[0]; R = Y - Z1 @ B
        return np.linalg.slogdet(_cov(R) + 1e-12 * np.eye(Y.shape[1]))[1]
    return max(0.0, 0.5 * (resid_logdet(Yt, Yp) - resid_logdet(Yt, np.concatenate([Yp, Xp], 1))) / math.log(2))


# ------------------------------------------------------------------ twin runs (closed loop)
def clone(obj):
    """deep copy that shares modules (rigs and parts keep module handles such as self.torch)"""
    import sys
    memo = {id(m): m for m in list(sys.modules.values()) if m is not None}; return copy.deepcopy(obj, memo)


def twin(rig, port, delta, T, rng):
    """two copies of the rig (the rig itself is left untouched), nudge `port` by delta (a random direction of length delta) for one tick in the copy, run both T ticks.
    Returns dict port -> |difference| per tick [T] (port values as rig.ports() gives them), and 'state' (rig.state_diff)."""
    a, b = clone(rig), clone(rig); shape = np.shape(rig.ports()[port]); d = rng.standard_normal(shape); d = delta * d / (np.linalg.norm(d) + 1e-12)
    b.nudge(port, d); out = {}
    for t in range(T):
        a.step(); b.step(); pa, pb = a.ports(), b.ports()
        for k in pa: out.setdefault(k, []).append(float(np.linalg.norm(np.asarray(pa[k]) - np.asarray(pb[k]))))
        out.setdefault('state', []).append(float(a.state_diff(b)))
    return {k: np.array(v) for k, v in out.items()}


def summarize_twin(runs, delta, tail=0.5):
    """runs: list of twin() outputs for one source port. Per target port: median peak gain (peak |diff| / delta), median latency (ticks to peak);
    for the body state: the half-life of the difference after its peak (ticks), and the ratio end/peak (>1 = the loop grew it)"""
    keys = runs[0].keys(); out = {}
    for k in keys:
        M = np.array([r[k] for r in runs]); peak = M.max(1); lat = M.argmax(1)
        d = dict(gain=round(float(np.median(peak / delta)), 4), latency=int(np.median(lat)))
        if k == 'state':
            hl = []
            for r in M:
                i = int(r.argmax()); p = r[i]
                after = np.nonzero(r[i:] < p / 2)[0]; hl.append(after[0] if len(after) else len(r) - i)
            d.update(half_life=float(np.median(hl)), end_over_peak=round(float(np.median(M[:, -1] / (peak + 1e-12))), 4))
        out[k] = d
    return out
