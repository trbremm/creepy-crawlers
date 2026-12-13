"""Why does the field leg fail below 1x? (log 2026-12-13 10:35, owner 09:33 "We need to understand why"). The leg alone, no bug.

Tests (env TEST = coupling | replay | modes | walk | all; PART default leg_field_half2_s3, CLOUDS default 12):
  coupling  each part point's summed input weight (row sum of W) and its pull from the arrow pattern, vs a 12x jitter-free cloud
  replay    the leg open loop on recorded teacher inputs; output error vs the 12x cloud, split into per-cloud gain/offset and residual
  modes     eigenvalues of the leg's update Jacobian (part points) at rest, per density
  walk      the millipede walk (4 segments, period 16, straight) per cloud, closed loop
Arms (ARMS, comma list): plain (CloudStrip, sigma 0.05), nojit (sigma 0), quad (each point of a ½x/¾x cloud stands for its arc:
links summed over Q sub-points of every source arc, so a narrow link bump is never missed), quadnoself (quad without the receiver's own arc).
Writes library/results/legwhy/<PART>_<TEST>.json."""
import os, sys, json, math, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault('JOB', 'leg')
import port as PT, fieldpart as FP, school as S
torch.set_num_threads(1)
PART = os.environ.get('PART', 'leg_field_half2_s3'); NCL = int(os.environ.get('CLOUDS', '12')); Q = os.environ.get('Q', '5')   # 'auto': q = ceil(2 / m), so every arc is read at >= 2x (the arc-link school, log 2026-12-13)
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,1.5,2,3').split(',')]
ARMS = os.environ.get('ARMS', 'plain,nojit,quad,quadnoself').split(',')
LAY, OUTS = S.LAYOUT['leg']


def qfor(m): return max(1, math.ceil(2 / m - 1e-9)) if Q == 'auto' else int(Q)


class GroupStrip:
    """A cloud at density m whose points each stand for an arc: built from a jitter-free CloudStrip at m*Q (even angles), grouping Q
    consecutive points of each slice. The state lives on the m-cloud (one value per group); the receiver is the group's middle point;
    the link from group J sums the big cloud's links from J's Q points (already divided by the big density, so the sum is the arc's share).
    noself: drop the links from the receiver's own group (the arc it sits in)."""
    def __init__(self, slots, m, rng, noself=False, loop=False, q=None):
        q = q or qfor(m); big = FP.CloudStrip(slots, m * q, rng, sigma=0.0, loop=loop); Q = q; self.S = big.S
        grp = torch.zeros(big.N, dtype=torch.long); rep = []; g = 0
        for s in range(big.S):
            idx = (big.sl == s).nonzero().flatten(); n = len(idx); ng = n // Q
            assert ng * Q == n, (n, Q)
            for k in range(ng):
                grp[idx[k * Q:(k + 1) * Q]] = g; rep.append(int(idx[k * Q + Q // 2])); g += 1
        rep = torch.tensor(rep); G = g; self.N = G
        Wg = torch.zeros(big.N, G).index_add_(1, grp, big.W)             # big receiver x group source
        W = Wg[rep]
        if noself: W = W.clone(); W[torch.arange(G), torch.arange(G)] = 0.0
        self.W, self.base, self.A, self.sl, self.th, self.isf = W, big.base[rep], big.A[rep], big.sl[rep], big.th[rep], big.isf[rep]
        cnt = torch.zeros(self.S).index_add_(0, self.sl, torch.ones(G))
        self.rd = torch.stack([torch.cos(self.th), torch.sin(self.th)], 1) * (2.0 / cnt[self.sl])[:, None]
        self.fidx = big.fidx; self.fw = big.fw[rep]

    zeros = FP.CloudStrip.zeros; step = FP.CloudStrip.step; arrows = FP.CloudStrip.arrows


def make(p, m, arm, seed):
    rng = np.random.default_rng(seed); slots = [None if c == 'F' else p for c in LAY]
    if arm == 'plain': return FP.CloudStrip(slots, m, rng)
    if arm == 'nojit': return FP.CloudStrip(slots, m, rng, sigma=0.0)
    if arm in ('quad', 'quadnoself'): return GroupStrip(slots, m, rng, noself=arm == 'quadnoself')
    raise ValueError(arm)


def ref_strip(p): return FP.CloudStrip([None if c == 'F' else p for c in LAY], 12.0, np.random.default_rng(12345), sigma=0.0)


def coupling(st, ref):
    """per part point: row sum c0 and arrow pull (sum_j W_ij (cos th_j, sin th_j)) projected on the point's own direction; compared to
    the reference cloud's value at the nearest angle in the same slice. Returns RMS relative errors."""
    out = {}
    for name, f in (('c0', lambda s: s.W.sum(1)),
                    ('c1', lambda s: (s.W * torch.cos(s.th[None, :] - s.th[:, None])).sum(1))):
        a, b = f(st), f(ref); err, mag = [], []
        for i in (~st.isf).nonzero().flatten().tolist():
            msk = (ref.sl == st.sl[i]) & ~ref.isf; j = msk.nonzero().flatten()
            dj = torch.remainder(ref.th[j] - st.th[i] + math.pi, 2 * math.pi) - math.pi; jj = j[dj.abs().argmin()]
            err.append(float(a[i] - b[jj])); mag.append(float(b[jj]))
        out[name] = dict(rms_err=float(np.sqrt(np.mean(np.square(err)))), rms_ref=float(np.sqrt(np.mean(np.square(mag)))), mean_err=float(np.mean(err)))
    return out


_DATA = {}
def teacher_inputs(n=int(os.environ.get('NSEQ', '16')), steps=240):
    if 'X' not in _DATA:
        X, Y = S.leg_dataset(None, n, np.random.default_rng(777), 1.0, steps=steps)   # [B, T, 2, 2], targets [B, T, 2]
        _DATA['X'], _DATA['Y'] = X, Y
    return _DATA['X'], _DATA['Y']


def run(st, X):
    h = st.zeros(X.shape[0]); out = []
    with torch.no_grad():
        for t in range(X.shape[1]): h, ar = st.step(h, X[:, t]); out.append(ar[:, OUTS, 0])
    return torch.stack(out, 1)


def modes(st, T=120):
    """rest state with zero fields, then eigenvalues of the update Jacobian restricted to part points"""
    with torch.no_grad():
        h = st.zeros(1)
        for _ in range(T): h, _ = st.step(h, torch.zeros(1, len(st.fidx), 2))
        u = st.A * h[0] + h[0] @ st.W.T + st.base; d = 1 - torch.tanh(u) ** 2
        J = (1 - PT.ALPHA) * torch.eye(st.N) + PT.ALPHA * d[:, None] * (torch.diag(st.A) + st.W)
        pi = (~st.isf).nonzero().flatten(); ev = torch.linalg.eigvals(J[pi][:, pi]).numpy()
    ev = ev[np.argsort(-np.abs(ev))]
    return dict(rho=float(np.abs(ev[0])), top=[[float(e.real), float(e.imag)] for e in ev[:4]], mean_sat=float(d[pi].mean()))


def walk(st, ns=4, P=16.0, steps=500, seed=0, steer=0.0, full=False):
    import milli as M
    from handcheck import teacher
    rng = np.random.default_rng(seed); e = M.Millipede(ns); e.reset(int(rng.integers(1 << 30))); side, sg = e.side, e.sg; hh = st.zeros(e.n)
    for t in range(steps):
        y = np.array([(-1) ** i * np.sin(2 * np.pi * (t - (i + 1)) / P) for i in range(ns)]) + 0.05 * rng.standard_normal(ns)
        f = S.leg_fields(y[sg], np.full(ns, steer)[sg], e.a, e.h, side)
        with torch.no_grad(): hh, ar = st.step(hh, torch.tensor(f, dtype=torch.float32))
        *_, info = e.step(ar[:, OUTS, 0].numpy())
    return dict(dist=float(np.hypot(info['x'], info['y'])), heading=float(info['heading'])) if full else float(np.hypot(info['x'], info['y']))


def main():
    test = os.environ.get('TEST', 'all'); p = FP.load(PART); ref = ref_strip(p); res = dict(part=PART, Q=Q, clouds=NCL, ms=MS, arms=ARMS)
    X, Y = teacher_inputs(); yref = run(ref, X); t0 = time.time()
    res['ref'] = dict(turn={f'{q:+.1f}': walk(ref, seed=0, steer=q, full=True)['heading'] for q in (-0.5, 0.0, 0.5)}, modes=modes(ref), walk=[walk(ref, seed=s) for s in range(3)], rmse_teacher=float(torch.sqrt(((yref[:, 10:] - Y[:, 10:]) ** 2).mean())))
    print(f"ref 12x: rho {res['ref']['modes']['rho']:.3f} walk {res['ref']['walk']} rmse vs teacher {res['ref']['rmse_teacher']:.3f} turn {res['ref']['turn']}", flush=True)
    for arm in ARMS:
        for m in MS:
            if arm.startswith('quad') and abs(round(16 * m * qfor(m)) - 16 * m * qfor(m)) > 1e-6: continue
            rows = []
            for c in range(NCL):
                st = make(p, m, arm, 1000 + c); r = dict(cloud=c)
                if test in ('coupling', 'all'): r['coupling'] = coupling(st, ref)
                if test in ('replay', 'all'):
                    y = run(st, X); e = (y - yref)[:, 10:]; a = yref[:, 10:].reshape(-1, 2); b = y[:, 10:].reshape(-1, 2); fit = []
                    for k in range(2):
                        A_ = torch.stack([a[:, k], torch.ones_like(a[:, k])], 1); sol = torch.linalg.lstsq(A_, b[:, k:k + 1]).solution.flatten()
                        res_k = b[:, k] - A_ @ sol; fit.append(dict(gain=float(sol[0]), offset=float(sol[1]), resid=float(res_k.pow(2).mean().sqrt())))
                    r['replay'] = dict(rmse_ref=float(e.pow(2).mean().sqrt()), rmse_teacher=float(((y - Y)[:, 10:]).pow(2).mean().sqrt()),
                                       per_seq=[float(v) for v in e.pow(2).mean((1, 2)).sqrt()], fit=fit)
                if test in ('modes', 'all'): r['modes'] = modes(st)
                if test in ('walk', 'all'): r['walk'] = [walk(st, seed=s) for s in range(3)]
                if test in ('turn', 'all'): r['turn'] = {f'{q:+.1f}': walk(st, seed=0, steer=q, full=True)['heading'] for q in (-0.5, 0.0, 0.5)}
                rows.append(r)
            res[f'{arm}@{m:g}'] = rows
            mean = lambda f: float(np.mean([f(r) for r in rows])); line = f'{arm:10s} {m:4g}x'
            if test in ('coupling', 'all'):
                line += ' c0 err %.3f/%.3f c1 err %.3f/%.3f' % (mean(lambda r: r['coupling']['c0']['rms_err']), rows[0]['coupling']['c0']['rms_ref'],
                                                             mean(lambda r: r['coupling']['c1']['rms_err']), rows[0]['coupling']['c1']['rms_ref'])
            if test in ('replay', 'all'):
                line += ' replay rmse %.3f gain %.2f/%.2f resid %.3f' % (mean(lambda r: r['replay']['rmse_ref']), mean(lambda r: r['replay']['fit'][0]['gain']),
                                                                       mean(lambda r: r['replay']['fit'][1]['gain']), mean(lambda r: r['replay']['fit'][0]['resid']))
            if test in ('modes', 'all'): line += ' rho %.3f (max %.3f)' % (mean(lambda r: r['modes']['rho']), max(r['modes']['rho'] for r in rows))
            if test in ('walk', 'all'):
                w = np.array([r['walk'] for r in rows]); line += ' walk %.1f zero %d/%d' % (w.mean(), int((w.mean(1) < 0.25 * np.mean(res['ref']['walk'])).sum()), len(rows))
            if test in ('turn', 'all'):
                H = np.array([[r['turn'][k] for k in ('-0.5', '+0.0', '+0.5')] for r in rows])
                line += ' heading at steer -.5/0/+.5: %.2f/%.2f/%.2f, straight |drift| %.2f (max %.2f)' % (*H.mean(0), np.abs(H[:, 1]).mean(), np.abs(H[:, 1]).max())
            print(line + f'  {time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results/legwhy', exist_ok=True); tag = os.environ.get('TAG', '')
    json.dump(res, open(f'{HERE}/results/legwhy/{PART}_{test}{tag}.json', 'w'), indent=1)


if __name__ == '__main__': main()


# ---------------------------------------------------------------- elastic links (owner 12-13 10:02 "Consider plastic/elastic volumes here")
def settle(st, p, mode='link', steps=int(os.environ.get('SETTLE_STEPS', '150')), seed=0):
    """Let a sparse cloud's links adjust to the points it got, offline ("sleep"), with no teacher and no task: the cloud replays recorded
    leg inputs and its links stretch so that its outputs match the same part at 1x (sigma 0, the baked part toys run). mode 'point': one gain
    per receiving point on all its incoming links (synaptic scaling); 'link': one factor per link (upper bound of elasticity). In place."""
    ref = FP.CloudStrip([None if c == 'F' else p for c in LAY], 1.0, np.random.default_rng(seed), sigma=0.0)
    if mode == 'rowsum':                      # no fitting: each part point's incoming links scaled so its row sum equals the 1x cloud's at the nearest angle
        g = rowsum_gain(st, ref); st.W = st.W * g[:, None]; return float(g.std())
    X, _ = teacher_inputs(); y1 = run(ref, X).detach(); W0 = st.W.clone(); rd0 = st.rd.clone()
    e = torch.zeros(1 if mode == 'global' else st.N, 1 if mode in ('point', 'global', 'readout') else st.N, requires_grad=True); opt = torch.optim.Adam([e], lr=0.05)
    rng = np.random.default_rng(seed + 1); crop = 80
    for it in range(steps):
        idx = torch.tensor(rng.integers(0, X.shape[0], 8)); w0 = int(rng.integers(0, X.shape[1] - crop))
        if mode == 'readout': st.rd = rd0 * (1 + torch.tanh(e))
        else: st.W = W0 * (1 + torch.tanh(e))
        h = st.zeros(8); out = []
        for t in range(crop): h, ar = st.step(h, X[idx, w0 + t]); out.append(ar[:, OUTS, 0])
        loss = ((torch.stack(out, 1) - y1[idx, w0:w0 + crop])[:, 10:] ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    if mode == 'readout': st.rd = (rd0 * (1 + torch.tanh(e))).detach()
    else: st.W = (W0 * (1 + torch.tanh(e))).detach()
    return float(loss)


def rowsum_gain(st, ref, lo=0.25, hi=4.0):
    a, b = st.W.sum(1), ref.W.sum(1); g = torch.ones(st.N)
    for i in (~st.isf).nonzero().flatten().tolist():
        j = ((ref.sl == st.sl[i]) & ~ref.isf).nonzero().flatten(); dj = torch.remainder(ref.th[j] - st.th[i] + math.pi, 2 * math.pi) - math.pi
        jj = j[dj.abs().argmin()]; r = float(b[jj] / a[i]) if abs(float(a[i])) > 1e-6 else 1.0; g[i] = min(hi, max(lo, r))
    return g


class Settled:
    def __new__(cls, slots, m, rng, loop=False, mode='link'):
        st = FP.CloudStrip(slots, m, rng, loop=loop); p = next(x for x in slots if x is not None)
        if isinstance(p, FP.FieldPart) and len(slots) == len(LAY): settle(st, p, mode)
        return st
