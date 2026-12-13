"""Two geometric dials at half density (log 2026-12-12, debt/research/2026-12-12-dial-heads-die-at-half-density.md). Nothing trained.
  MODE=even  PART=twoway_s2      : the shelf two-way part, but ½x keeps every other point BY ANGLE (an even half ring) instead of a random 8 of 16
  MODE=field FPART=frelay_L1H3_s1: a dial built from the field relay (library/fieldpart.py), backward strip = the same field part with G negated
  MODE=shelf                     : the dial as on main (control)
Each ring: energy-kit walk test (32 dials x 1000 random +-1 ticks) and the decide bench (32 dials, directed travel).
  MODE=even PART=twoway_s2 MS=0.5 SEEDS=0-5 python energy/dial_geo.py -> energy/results/dial_geo_<mode>_<part>.json"""
import os, sys, copy, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'decide'), os.path.join(ROOT, 'library')):
    if p not in sys.path: sys.path.insert(0, p)
import dial as D, density as DN, fieldpart as FP, lib, twoway as TW, dial_energy as ED
assert D.__file__.endswith(os.path.join('decide', 'dial.py'))

MODE, PART, FPART = os.environ.get('MODE', 'shelf'), os.environ.get('PART', 'twoway_s2'), os.environ.get('FPART', '')
MS = [float(x) for x in os.environ.get('MS', '0.5').split(',')]; SEEDS = ED._rng(os.environ.get('SEEDS', '0-5'))


class EvenRng:
    """an rng whose choice(K, n) keeps every (K/n)-th point by angle, from a random start (an even half ring); all else delegated"""
    def __init__(self, rng, th): self.r, self.th = rng, th
    def choice(self, K, n, replace=False):
        o = np.argsort(self.th.numpy()); st = K // n; return np.sort(o[int(self.r.integers(st))::st][:n])
    def __getattr__(self, a): return getattr(self.r, a)


_init = D.Dial.__init__
def init(self, W, m=1.0, seed=0, part=D.DPART, n=D.DN_SL, start=0.0):
    _init(self, W, m, seed, part, n, start)
    if MODE == 'even' and m < 1:
        p = lib.load(part); mk = lambda q: DN.DenseStrip([q] * n, m, True, EvenRng(np.random.default_rng(seed), p['th']), loop=True)
        self.fw, self.bw = mk(p), mk(TW.flip(p))
    elif MODE == 'field':
        fp = FP.load(FPART); fb = copy.deepcopy(fp); fb.G.data = -fb.G.data
        self.fw = FP.CloudStrip([fp] * n, m, np.random.default_rng(seed), loop=True); self.bw = FP.CloudStrip([fb] * n, m, np.random.default_rng(seed), loop=True)
    else: return
    ang = 2 * math.pi * self.fw.sl.float() / n; x = torch.where(torch.cos(ang - start) > 1e-6, 0.8, -0.8)
    self.h = (x * torch.cos(self.fw.th))[None].repeat(W, 1); self.ar = self.fw.arrows(self.h)
D.Dial.__init__ = init

if __name__ == '__main__':
    out = []; name = FPART if MODE == 'field' else PART
    for m in MS:
        for s in SEEDS:
            w = ED.walk(PART, m, s); b = D.bench(PART, m, s, B=32)
            r = dict(mode=MODE, part=name, m=m, seed=s, walk_alive=w['alive'], L_med=round(w['L_med'], 3), err_med=round(b['err_med'], 2),
                     right=round(b['right'], 3), bench_alive=b['alive_end']); out.append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(os.path.join(HERE, 'results', f'dial_geo_{MODE}_{name}{os.environ.get("TAG", "")}.json'), 'w'), indent=1)
