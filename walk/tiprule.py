"""Can a hand-written rule hold a touch near the tip at all? (2026-12-09, after the tip school failed, LOG 01:xx)
The scale rule (tentcomb.ScaleRule) curls the joints from the bottom of the touched segment down 0.4 m: for a touch on the last segments
there is almost nothing below. Variant BACK: the curl window starts BACK metres ABOVE the bottom of the touched segment (joints above the
touch join the wrap). Tested on the tip touches (segments 12-15 of 16) of the tipboards set (TIPS touches, seed 88_816), the true touch.
  python tiprule.py  -> results/feel/tiprule.json"""
import os, sys, json
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('TAG', '_trk')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentfeel as F  # before tentacle
import tentcomb as C, tentacle as tt


class BackRule:
    def __init__(self, p, back, kappa): self.p, self.back, self.kappa, self.q = p, back, kappa, None
    def __call__(self, W, own, P, t):
        if self.q is None:
            d = np.arange(F.N) * F.SL - C.zend(self.p)
            self.q = np.where((d > -self.back - 1e-9) & (d < C.REACH - 1e-9), -self.p['side'] * min(tt.JMAX, self.kappa * F.SL), 0.0)
        return F.acts_for(self.q, W)


def job(a):
    back, kappa, p = a; C.set_n(16); return float(F.episode(p, BackRule(p, back, kappa))['held'])


if __name__ == '__main__':
    from multiprocessing import Pool
    n = 16; _s = C.set_n
    def _tip(n): _s(n); F.SEGS = tuple(k for k in range(n) if 0.2 - 1e-9 <= k * F.SL)
    C.set_n = _tip; allp = C.touches(n, 300, 88_800 + n); C.set_n = _s
    ps = [p for p in allp if p['seg'] >= 12]; mid = [p for p in allp if p['seg'] < 12][:60]
    res = {}
    with Pool(4) as pool:
        for back in (0.0, 0.1, 0.2):
            for kappa in (8.0,):
                h = pool.map(job, [(back, kappa, p) for p in ps]); hm = pool.map(job, [(back, kappa, p) for p in mid])
                by = {k: [int(sum(x for x, p in zip(h, ps) if p['seg'] == k)), sum(1 for p in ps if p['seg'] == k)] for k in range(12, 16)}
                res[f'back{back}'] = dict(tip=float(np.mean(h)), n_tip=len(ps), by_seg=by, mid=float(np.mean(hm)), n_mid=len(mid))
                print(back, json.dumps(res[f'back{back}']), flush=True)
    json.dump(res, open(f'{HERE}/results/feel/tiprule.json', 'w'), indent=1)
