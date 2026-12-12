"""Zeta of the shelf: treat ready capabilities (jobs) as primes, boards as multisets of parts, cost = learned numbers.
Log 2026-12-12 21:28 (predictions P1a-c). Nothing trained, no torch needed (reads docs/catalog/shelf_points.js and library/parts/*.json).

  Z(x) = prod over primes p of 1 / (1 - x^c_p)   (Euler product; coefficient of x^B = number of boards costing exactly B)
Checks: P1a the product equals brute-force enumeration (code check); P1b a closed-form growth estimate (leading-order polynomial asymptote,
and a saddle-point estimate) vs the exact count of boards within budget B; P1c what the zeta says that counting does not.
  python zeta/shelfzeta.py   -> zeta/results/shelfzeta.json"""
import json, glob, math, os, itertools, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')


def shelf():
    s = open(os.path.join(ROOT, 'docs/catalog/shelf_points.js')).read(); i = s.index('SHELF_POINTS = ') + len('SHELF_POINTS = ')
    pts, _ = json.JSONDecoder().raw_decode(s[i:]); jobs = collections.defaultdict(list); composite = {}
    for f in glob.glob(os.path.join(ROOT, 'library/parts/*.json')):
        m = json.load(open(f)); n = m['name']
        for k in ('stands_on', 'from_part', 'base'):
            if k in m: composite[m['job']] = composite.get(m['job'], []) + [k]
        if n in pts and pts[n].get('ready') and m.get('ready'): jobs[m['job']].append((pts[n]['n'], n))
    primes = {j: min(v)[0] for j, v in jobs.items()}
    return primes, {j: v for j, v in composite.items() if j in primes}


def euler(costs, B):
    """coefficients of prod 1/(1 - x^c) up to x^B (exact integers)"""
    a = [0] * (B + 1); a[0] = 1
    for c in costs:
        for b in range(c, B + 1): a[b] += a[b - c]
    return a


def brute(costs, B):
    a = [0] * (B + 1)
    def rec(i, left):
        if i == len(costs): a[B - left] += 1; return
        k = 0
        while k * costs[i] <= left: rec(i + 1, left - k * costs[i]); k += 1
    rec(0, B); return a


def poly_asym(costs, B):
    """leading term of the number of boards costing <= B: B^P / (P! prod c)  (valid when B >> sum of costs)"""
    P = len(costs); return math.exp(P * math.log(B) - math.lgamma(P + 1) - sum(math.log(c) for c in costs))


def saddle(costs, B):
    """saddle-point estimate of sum_{b<=B} a_b: minimise log Z(x) - B log x - log(1 - x) over x in (0,1), Gaussian correction"""
    def F(t):                                   # x = e^-t
        return -sum(math.log1p(-math.exp(-t * c)) for c in costs) + B * t - math.log1p(-math.exp(-t))
    lo, hi = 1e-6, 5.0
    for _ in range(200):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if F(m1) < F(m2): hi = m2
        else: lo = m1
    t = (lo + hi) / 2; h = 1e-4 * t; F2 = (F(t + h) - 2 * F(t) + F(t - h)) / h ** 2
    return math.exp(F(t)) / math.sqrt(2 * math.pi * F2), t


if __name__ == '__main__':
    primes, comp = shelf(); costs = sorted(primes.values()); B = 2000
    a = euler(costs, B); cum = np.cumsum([float(x) for x in a])
    small = [c for c in costs if c <= 73][:8]; ok = euler(small, 400) == brute(small, 400)
    gaps = [b for b in range(B + 1) if a[b] == 0]
    rows = []
    for Bq in (100, 155, 250, 500, 1000, 2000):
        exact = cum[Bq]; pa = poly_asym(costs, Bq); sd, t = saddle(costs, Bq)
        rows.append(dict(B=Bq, exact=exact, poly=pa, poly_ratio=pa / exact, saddle=sd, saddle_ratio=sd / exact, growth_per_point=t))
    # what the zeta cannot see: jobs that do the same thing under different names (same capability, different school)
    fam = collections.defaultdict(list)
    for j in primes: fam[j.split(' ')[0].split('_')[0]].append(j)
    out = dict(primes=primes, n_primes=len(costs), cost_counts=dict(collections.Counter(costs)), declared_composites=comp,
               euler_equals_brute=ok, holes=dict(n=len(gaps), largest=max(gaps), below_min=costs[0], list_head=gaps[:40]),
               growth=rows, same_family=[v for v in fam.values() if len(v) > 1])
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'results', 'shelfzeta.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'primes'}, indent=1))
