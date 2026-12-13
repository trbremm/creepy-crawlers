"""What a part keeps when it grows or shrinks (owner RESEARCH 2026-12-13 14:14, "self-growing brains"; log 2026-12-13 1418, write-up GROWING.md).

A LINEAGE is one 2x cloud of a strip (FieldPart slices and port slices at even angles, 32 points each, jitter fixed per point). ½x and 1x
are every 4th and every 2nd point of it, so growing ½x -> 1x -> 2x inserts new points between old ones and nothing old moves. Links stay
density-averaged (a subset's links are the 2x links times the stride, the same as CloudStrip at that density).

Plasticity: one gain per receiving point on its incoming links (W -> g[:, None] * W0), the 'point' rung of settle_survey (synaptic scaling).
Skill: the part slices' arrows should match TARGET = the same part at exact 1x (no jitter) with each slice's arrow passed through a new
body map (squash one axis to KAPPA, axis at a random angle per slice). KAPPA=1: nothing new, only the sample's own losses.
Learning and sleeping are offline fits on slow random field inputs (settle_survey.slow_fields), seeds disjoint from the test inputs.

  python library/grow_survey.py <part> [...]     -> results/grow_survey/<part>_k<KAPPA>.json
  env: KAPPA (0.5), LINEAGES (3), LIN0 (0: first lineage seed; 3 = fresh lineages for the gate test), STEPS (80), HARM (2: harmonics kept by 'smooth'),
       SHORT (0; e.g. 15: after growth, learn the task SHORT steps from reset / keep / sleep_self: does sleeping on the past self save learning?)"""
import os, sys, json, math, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, fieldpart as FP, settle_survey as SS
torch.set_num_threads(1)
KAPPA = float(os.environ.get('KAPPA', '0.5')); LIN = int(os.environ.get('LINEAGES', '3')); LIN0 = int(os.environ.get('LIN0', '0')); STEPS = int(os.environ.get('STEPS', '80'))
HARM = int(os.environ.get('HARM', '2')); SHORT = int(os.environ.get('SHORT', '0')); B, T, WARM = 8, 40, 5
OUT = f'{HERE}/results/grow_survey'; os.makedirs(OUT, exist_ok=True)
LAYOUT = dict(frelay_L1H3_s3='F' + 'P' * 12, wave_invert_field_s3='F' + 'P' * 12, seek_v3_field_s1='FPP', nangle_field_s1='FPP',
              angle_field_s1='FPP', leg_field_half2_s3='FPP')
STRIDE = {0.5: 4, 1.0: 2, 2.0: 1}


def local_index(st):
    li = torch.zeros(st.N, dtype=torch.long)
    for s in range(st.S):
        idx = (st.sl == s).nonzero().flatten(); li[idx] = torch.arange(len(idx))
    return li


def subset(top, stride):
    """the strip made of every stride-th point of each slice of the 2x cloud (links re-averaged: times stride)"""
    keep = (local_index(top) % stride == 0).nonzero().flatten(); st = object.__new__(FP.CloudStrip)
    st.S, st.N = top.S, len(keep); st.keep = keep
    for a in ('th', 'sl', 'isf', 'base', 'A', 'xyz'): setattr(st, a, getattr(top, a)[keep])
    st.W = top.W[keep][:, keep] * stride
    cnt = torch.zeros(st.S).index_add_(0, st.sl, torch.ones(st.N))
    st.rd = torch.stack([torch.cos(st.th), torch.sin(st.th)], 1) * (2.0 / cnt[st.sl])[:, None]
    st.fidx = top.fidx; st.fw = top.fw[keep]; st.W0 = st.W.clone(); return st


def run(st, f, g=None):
    """part-slice arrows (B, T, S, 2) for field inputs f; g = per-point gain on incoming links"""
    st.W = st.W0 if g is None else st.W0 * g[:, None]
    h = st.zeros(f.shape[0]); xs = []
    for t in range(f.shape[1]): h, ar = st.step(h, f[:, t]); xs.append(ar)
    return torch.stack(xs, 1)


def body_map(S, rng):
    M = []
    for s in range(S):
        a = rng.uniform(0, math.pi); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        M.append(R @ np.diag([1.0, KAPPA]) @ R.T)
    return torch.tensor(np.array(M), dtype=torch.float32)


@torch.enable_grad()
def fit(st, target, rng, g0=None, steps=None):
    """one gain per receiving point (part points only) so st's arrows match target(f); starts from g0"""
    g0 = torch.ones(st.N) if g0 is None else g0.clone(); e = torch.zeros(st.N, requires_grad=True); opt = torch.optim.Adam([e], lr=0.05)
    part = (~st.isf).float()
    for it in range(steps or STEPS):
        f = SS.slow_fields(B, T, len(st.fidx), rng)
        with torch.no_grad(): y = target(f)
        g = g0 * (1 + part * torch.tanh(e)); x = run(st, f, g)
        loss = ((x - y)[:, WARM:] ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    return (g0 * (1 + part * torch.tanh(e))).detach()


def harmonics(th, H):
    cols = [torch.ones_like(th)]
    for k in range(1, H + 1): cols += [torch.cos(k * th), torch.sin(k * th)]
    return torch.stack(cols, 1)


def smooth(small, g, big, H=HARM):
    """per slice: least-squares harmonics 0..H of the small cloud's gains in angle, evaluated at every point of big"""
    out = torch.ones(big.N); resid = []
    for s in range(big.S):
        a = ((small.sl == s) & ~small.isf).nonzero().flatten(); b = ((big.sl == s) & ~big.isf).nonzero().flatten()
        if len(a) == 0: continue
        X = harmonics(small.th[a], H); c = torch.linalg.lstsq(X.double(), g[a].double()[:, None]).solution
        out[b] = (harmonics(big.th[b], H).double() @ c).flatten().float()
        r = g[a].double() - (X.double() @ c).flatten(); v = ((g[a] - g[a].mean()) ** 2).sum()
        if v > 1e-10: resid.append(float((r ** 2).sum() / v))
    return out, (float(np.mean(resid)) if resid else 0.0)


def carry(small, g, big):
    """old points keep their gain; each new point takes the mean of the two nearest old points in its slice (angle)"""
    out = torch.ones(big.N); pos = {int(k): i for i, k in enumerate(small.keep)}
    for j in range(big.N):
        if big.isf[j]: continue
        k = int(big.keep[j])
        if k in pos: out[j] = g[pos[k]]; continue
        a = ((small.sl == big.sl[j]) & ~small.isf).nonzero().flatten()
        d = torch.remainder(small.th[a] - big.th[j] + math.pi, 2 * math.pi) - math.pi
        out[j] = g[a[d.abs().argsort()[:2]]].mean()
    return out


def prune(big, g, small):
    pos = {int(k): i for i, k in enumerate(big.keep)}; return torch.tensor([float(g[pos[int(k)]]) for k in small.keep])


def score(st, g, target, ftest):
    with torch.no_grad(): return float(((run(st, ftest, g) - target(ftest))[:, WARM:] ** 2).mean())


def lineage(name, fp, lay, L):
    rng = np.random.default_rng(7000 + L); slots = [None if c == 'F' else fp for c in lay]
    top = FP.CloudStrip(slots, 2.0, rng, loop=False); top.keep = torch.arange(top.N); top.W0 = top.W.clone()
    ref = FP.CloudStrip(slots, 1.0, rng, sigma=0.0, loop=False); ref.W0 = ref.W.clone(); M = body_map(top.S, rng)
    def target(f):
        y = run(ref, f); return torch.einsum('sij,btsj->btsi', M, y)
    C = {m: subset(top, k) for m, k in STRIDE.items()}
    tr = np.random.default_rng(100 + L); ftest = SS.slow_fields(32, T, len(top.fidx), np.random.default_rng(999 + L))
    selfnet = lambda st, g: (lambda f: run(st, f, g))
    r = dict(lineage=L, n={str(m): C[m].N for m in C})
    # live learning while small, and growth
    gs = fit(C[0.5], target, tr); r['small'] = dict(reset=score(C[0.5], None, target, ftest), learned=score(C[0.5], gs, target, ftest))
    _, r['small']['fine_share'] = smooth(C[0.5], gs, C[0.5])
    r['gain_spread_small'] = float(gs[~C[0.5].isf].std())
    for m in (1.0, 2.0):
        big = C[m]; gk = carry(C[0.5], gs, big); gm, _ = smooth(C[0.5], gs, big)
        d = dict(reset=score(big, None, target, ftest), keep=score(big, gk, target, ftest), smooth=score(big, gm, target, ftest))
        gsl = fit(big, selfnet(C[0.5], gs), tr, g0=gk); d['sleep_self'] = score(big, gsl, target, ftest)
        # an internal gate (no teacher): did the small self learn something, or only make up for being small? Compare its behaviour with
        # the grown genome's, against how far the small genome sits from the grown genome, on replayed inputs (seed disjoint from tests)
        with torch.no_grad():
            fg = SS.slow_fields(16, T, len(top.fidx), np.random.default_rng(4321 + L)); yb = run(big, fg)
            d['learned_vs_grown'] = float(((run(C[0.5], fg, gs) - yb)[:, WARM:] ** 2).mean()); d['small_vs_grown'] = float(((run(C[0.5], fg) - yb)[:, WARM:] ** 2).mean())
        grl = fit(big, target, tr); d['relearn'] = score(big, grl, target, ftest)
        if SHORT:   # live learning after growth with a short budget: from the genome, from the carried gains, from the sleep
            for arm, g0 in (('reset', None), ('keep', gk), ('sleep_self', gsl)):
                d[f'{arm}_then_task'] = score(big, fit(big, target, np.random.default_rng(500 + L), g0=g0, steps=SHORT), target, ftest)
        r[f'grow_{m:g}x'] = d
    # learned at 1x, pruned to ½x
    g1 = fit(C[1.0], target, tr); gp = prune(C[1.0], g1, C[0.5])
    d = dict(reset=score(C[0.5], None, target, ftest), keep=score(C[0.5], gp, target, ftest), past_1x=score(C[1.0], g1, target, ftest))
    gsl = fit(C[0.5], selfnet(C[1.0], g1), tr, g0=gp); d['sleep_self'] = score(C[0.5], gsl, target, ftest)
    d['relearn'] = r['small']['learned']; r['shrink_half'] = d
    return r


def kept(d, arm):
    den = d['reset'] - d['relearn']; return (d['reset'] - d[arm]) / den if abs(den) > 1e-9 else float('nan')


def main(names):
    for name in names:
        fp = FP.load(name); res = dict(part=name, kappa=KAPPA, steps=STEPS, harm=HARM, lineages=[]); t0 = time.time()
        for L in range(LIN0, LIN0 + LIN):
            r = lineage(name, fp, LAYOUT[name], L); res['lineages'].append(r)
            line = [f"{name} k{KAPPA:g} L{L} small {r['small']['reset']:.4f}->{r['small']['learned']:.4f} fine {r['small']['fine_share']:.2f}"]
            for key in ('grow_1x', 'grow_2x', 'shrink_half'):
                d = r[key]; arms = [a for a in ('keep', 'smooth', 'sleep_self', 'reset_then_task', 'sleep_self_then_task') if a in d]
                line.append(f"{key}: reset {d['reset']:.4f} relearn {d['relearn']:.4f} " + ' '.join(f"{a} {d[a]:.4f} ({kept(d, a):+.2f})" for a in arms))
            print(' | '.join(line), f'{time.time() - t0:.0f}s', flush=True)
            json.dump(res, open(f"{OUT}/{name}_k{KAPPA:g}{os.environ.get('TAG', '')}.json", 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
