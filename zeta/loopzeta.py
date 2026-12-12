"""Loop zeta of a board: does a zeta function of the wiring predict loop stability better than plain spectral radius?
Log 2026-12-12 21:28 (predictions). Nothing trained.

The board is the choice dial ring (decide/dial.py: twoway_s1-3 closed into 12 slices, one half-ring head). For each ring (part, density m,
cloud seed) we linearize one step at the head (forward and backward ring, head at each of the 12 slices): J = d h(t+1) / d h(t).
From J (and from it alone, before any run) we compute:
  baselines  rho(J) median / max over head places, points per slice (min), slice tilt (max, mean), links, trace(J^12)
  Z1         dynamical (Artin-Mazur/Ruelle) zeta at z = 1: log zeta(1) = -log|det(I - J)|, the weighted sum over all closed loops
  Z2         Ihara (non-backtracking) zeta: spectral radius of the weighted Hashimoto edge operator B (walks that never step straight back)
  Z3         winding zeta (L-function with a character on the ring): links crossing the seam slice 11 -> 0 get a phase e^(i theta);
             rho(theta). wind_drop = rho(0) - rho(pi): how much of the leading loop weight must go round the ring.
Outcome (run after): share of 32 heads alive after 1000 random +-1 ticks (the energy-kit walk test, branch claude/project-thread-tk7003).

  python zeta/loopzeta.py                       -> zeta/results/loopzeta_<tag>.json
Env: PARTS (twoway_s1,twoway_s2,twoway_s3), MS (0.5,1,2,3), SEEDS (cloud seeds at <1x, e.g. 0-5), SEEDS_HI (seeds at >=1x, e.g. 0-1),
     WALK (1: run the walk outcome too), NB (1: Ihara operator), TAG"""
import os, sys, json, math, time
import numpy as np, torch
import scipy.sparse as sp, scipy.sparse.linalg as spl
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'decide'), os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
import dial as D, energy as E

def _rng(s):
    a, b = (s.split('-') + [None])[:2]; return list(range(int(a), int(b) + 1)) if b else [int(x) for x in s.split(',')]
PARTS = os.environ.get('PARTS', 'twoway_s1,twoway_s2,twoway_s3').split(',')
MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]
SEEDS, SEEDS_HI = _rng(os.environ.get('SEEDS', '0-5')), _rng(os.environ.get('SEEDS_HI', '0-1'))
WALK, NB, TAG = os.environ.get('WALK', '1') == '1', os.environ.get('NB', '1') == '1', os.environ.get('TAG', '')


def headlen(d): return np.hypot(*d.vec().T)


def walk(part, m, seed, B=32, T=1000):
    """the energy-kit walk test (energy/dial.py on tk7003, same rng): alive share after T random +-1 ticks (head length >= .3 throughout)"""
    d = D.Dial(B, m, seed, part); rng = np.random.default_rng(500 + seed); alive = np.ones(B, bool)
    for t in range(T):
        d.tick(rng.choice([-1, 1], B)); alive &= headlen(d) >= 0.3
    return float(alive.mean())


def jacobians(part, m, seed, n=12):
    """J of the forward and the backward step with the head at each slice (as energy/dial.py ringstats on tk7003)"""
    d = D.Dial(n, m, seed, part)
    for i in range(n):
        for _ in range(i): d.tick(np.where(np.arange(n) == i, 1, 0))
    out = []
    for st in (d.fw, d.bw):
        h0 = d.h.clone(); h1, _ = st.step(h0)
        v = E.VolView('r', st.W, st.A, None, lambda: d.h)
        for i in range(n): out.append(E.jacobian(v, h0[i], h1[i])[0].double().numpy())
    return d, out


def seam_mask(sl, n):
    """+1 where the link carries slice n-1 -> 0 (forward round), -1 for 0 -> n-1, 0 elsewhere; J[i, j] is from j to i"""
    si, sj = sl[:, None], sl[None, :]; dd = si - sj
    return np.where(dd < -n // 2, 1, np.where(dd > n // 2, -1, 0))


def rho(M): return float(np.abs(np.linalg.eigvals(M)).max())


def hashimoto_rho(J):
    """spectral radius of the weighted non-backtracking operator: B[(a->b), (b->c)] = J[c, b], c != a (self links: a->a may follow anything)"""
    N = J.shape[0]; src, dst = np.nonzero(J.T)                       # edge e: src -> dst, weight J[dst, src]
    w = J[dst, src]; E_ = len(src)
    out_of = [[] for _ in range(N)]
    for e in range(E_): out_of[src[e]].append(e)
    rows, cols, vals = [], [], []
    for e in range(E_):                                               # walk e then f: f leaves dst[e], and does not go back to src[e]
        a, b = src[e], dst[e]
        for f in out_of[b]:
            c = dst[f]
            if a != b and c == a and f != e: continue                  # immediate reversal of a real link
            rows.append(f); cols.append(e); vals.append(w[f])
    Bm = sp.csr_matrix((vals, (rows, cols)), shape=(E_, E_))
    try: ev = spl.eigs(Bm, k=1, which='LM', return_eigenvectors=False, maxiter=5000, tol=1e-6)
    except spl.ArpackNoConvergence as ex: ev = ex.eigenvalues if len(ex.eigenvalues) else np.array([np.nan])
    return float(np.abs(ev).max()), E_


def ring_measures(part, m, seed, n=12):
    d, Js = jacobians(part, m, seed, n)
    sl = d.fw.sl.numpy(); cnt = np.bincount(sl, minlength=n)
    u = np.stack([np.cos(d.fw.th.numpy()), np.sin(d.fw.th.numpy())], 1)
    tilt = np.array([np.linalg.norm(u[sl == k].sum(0)) / cnt[k] for k in range(n)])
    S = seam_mask(sl, n)
    R = dict(rho=[], z1=[], tr12=[], wind_pi=[], wind_q=[], nb=[])
    for k, J in enumerate(Js):
        ev = np.linalg.eigvals(J); R['rho'].append(float(np.abs(ev).max()))
        R['z1'].append(float(-np.log(np.abs(1 - ev)).sum()))           # log zeta(1) = -log|det(I - J)|
        R['tr12'].append(float(np.real((ev ** 12).sum())))             # weighted closed walks of length 12 (one lap)
        R['wind_pi'].append(rho(J * np.exp(1j * math.pi * S)))         # character -1 on the seam
        R['wind_q'].append(rho(J * np.exp(1j * math.pi / 2 * S)))      # quarter character
        if NB and k % 6 == 0:                                          # Ihara at 4 of the 24 head states (cost)
            r, ne = hashimoto_rho(J - np.diag(np.diag(J)) + np.diag(np.diag(J))); R['nb'].append(r)
    out = dict(part=part, m=m, seed=seed, N=int(d.fw.N), links=int((d.fw.W != 0).sum()), cnt_min=int(cnt.min()),
               tilt_max=float(tilt.max()), tilt_mean=float(tilt.mean()))
    rr = np.array(R['rho'])
    out.update(rho_med=float(np.median(rr)), rho_max=float(rr.max()),
               z1_med=float(np.median(R['z1'])), z1_max=float(np.max(R['z1'])), z1_per_pt=float(np.median(R['z1'])) / d.fw.N,
               tr12_med=float(np.median(R['tr12'])),
               wind_drop_med=float(np.median(rr - np.array(R['wind_pi']))), wind_drop_min=float(np.min(rr - np.array(R['wind_pi']))),
               wind_q_drop_med=float(np.median(rr - np.array(R['wind_q']))))
    if R['nb']: out.update(nb_med=float(np.median(R['nb'])), nb_max=float(np.max(R['nb'])))
    return out


if __name__ == '__main__':
    torch.set_num_threads(1); res = []
    for part in PARTS:
        for m in MS:
            for s in (SEEDS if m < 1 else SEEDS_HI):
                t0 = time.time(); r = ring_measures(part, m, s)
                if WALK: r['alive'] = walk(part, m, s)
                r['sec'] = round(time.time() - t0, 1); res.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'results', f'loopzeta{TAG}.json'), 'w'), indent=1)
