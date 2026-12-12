"""Energy kit on the choice dial (decide/dial.py): why heads die at half density, and whether a link scale (heat) fixes it.
Log 2026-12-09 2201. Nothing trained.

  JOB=kit   python energy/dial_energy.py   -> per ring: rho of the forward step at head states, saturation, |h|, points per slice,
                                       walk test (32 dials x 1000 random +-1 ticks): alive share, head length, slices where heads die
  JOB=heat  python energy/dial_energy.py   -> links x k at the given densities: walk test + decide bench (tracking)
Env: PARTS (twoway_s1,twoway_s2,twoway_s3), MS (0.5,1,2,3), SEEDS (cloud seeds, e.g. 0-5), KS (heat factors), TAG"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'decide'), os.path.join(ROOT, 'library')):
    if p not in sys.path: sys.path.insert(0, p)
import dial as D, energy as E

PARTS = os.environ.get('PARTS', 'twoway_s1,twoway_s2,twoway_s3').split(',')
MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]
def _rng(s):
    a, b = (s.split('-') + [None])[:2]; return list(range(int(a), int(b) + 1)) if b else [int(x) for x in s.split(',')]
SEEDS = _rng(os.environ.get('SEEDS', '0-5'))
KS = [float(x) for x in os.environ.get('KS', '1.0').split(',')]
TAG = os.environ.get('TAG', '')


def heat(d, k):
    d.fw.W = d.fw.W * k; d.bw.W = d.bw.W * k; return d


def headlen(d): return np.hypot(*d.vec().T)


def walk(part, m, seed, k=1.0, B=32, T=1000):
    """random +-1 ticks; returns alive share over time, final head lengths, the slice under the head front when a head died"""
    d = heat(D.Dial(B, m, seed, part), k); rng = np.random.default_rng(500 + seed); L0 = headlen(d)
    alive = np.ones(B, bool); died_at = []; Ls = []
    for t in range(T):
        d.tick(rng.choice([-1, 1], B)); L = headlen(d); Ls.append(L.copy())
        new = alive & (L < 0.3)
        for i in np.where(new)[0]: died_at.append(int(t))
        alive &= L >= 0.3
    Ls = np.array(Ls)
    return dict(alive=float(alive.mean()), L_start=float(L0.mean()), L_med=float(np.median(Ls)), L_p10=float(np.percentile(Ls, 10)),
                died_t=died_at[:10])


def ringstats(part, m, seed, k=1.0, B=12):
    """rho of the forward step at 12 head positions (one per slice); saturation; points per slice; head length per tick"""
    d = heat(D.Dial(B, m, seed, part), k)
    for i in range(B):                                   # dial i turned i ticks forward (head at slice i)
        for _ in range(i): d.tick(np.where(np.arange(B) == i, 1, 0))
    h0 = d.h.clone(); h1, _ = d.fw.step(h0)
    v = E.VolView('fw', d.fw.W, d.fw.A, d.fw.isf if d.fw.isf.any() else None, lambda: d.h)
    rhos, sat = [], []
    for i in range(B):
        J, t = E.jacobian(v, h0[i], h1[i]); rhos.append(E.spectral_radius(J)); sat.append(float((t.abs() > E.SAT).float().mean()))
    cnt = torch.zeros(d.n).index_add_(0, d.fw.sl, torch.ones(d.fw.N)).numpy()
    # arrow tilt per slice: |sum of unit point directions| / count (0 = even ring, 1 = all points one way)
    u = torch.stack([torch.cos(d.fw.th), torch.sin(d.fw.th)], 1)
    tilt = (torch.zeros(d.n, 2).index_add_(0, d.fw.sl, u).norm(dim=1) / torch.tensor(cnt)).numpy()
    # per-tick head length over 24 forward ticks from a clean head (dial 0)
    d2 = heat(D.Dial(1, m, seed, part), k); L = [float(headlen(d2)[0])]
    for _ in range(24): d2.tick([1]); L.append(float(headlen(d2)[0]))
    return dict(rho_med=float(np.median(rhos)), rho_max=float(np.max(rhos)), sat=float(np.mean(sat)), habs=float(h1.abs().mean()),
                cnt_min=int(cnt.min()), cnt_max=int(cnt.max()), tilt_max=float(tilt.max()), tilt_mean=float(tilt.mean()),
                L_tick=[round(x, 3) for x in L[::4]])


def bench(part, m, seed, k):
    """decide/dial.py bench with the ring's links x k"""
    old = D.Dial.__init__
    def init(self, *a, **kw): old(self, *a, **kw); heat(self, k)
    D.Dial.__init__ = init
    try: return D.bench(part, m, seed, B=32)
    finally: D.Dial.__init__ = old


if __name__ == '__main__':
    job = os.environ.get('JOB', 'kit'); out = []
    for part in PARTS:
        for m in MS:
            for s in (SEEDS if m < 1 else SEEDS[:2]):
                for k in KS:
                    r = dict(part=part, m=m, seed=s, k=k)
                    if job == 'kit': r.update(ringstats(part, m, s, k)); r.update(walk(part, m, s, k))
                    else:
                        r.update(walk(part, m, s, k)); b = bench(part, m, s, k)
                        r.update(err_med=b['err_med'], right=b['right'], b_alive=b['alive_end'])
                    out.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'results', f'dial_{job}{TAG}.json'), 'w'), indent=1)
