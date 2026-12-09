"""Export the arrow adders (shelf sum_avg_s*, field fsum_L1H3_s*) for the density toy (docs/density/), with a replay check.
  python library/export_density.py   -> docs/density/density_parts.js
The page builds clouds at any density in JS with the same link rule as library/fieldpart.CloudStrip. The replay: one fixed cloud per part
(points exported) driven by fixed arrows for 60 ticks; the page rebuilds the links from the exported points and compares its arrows."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'fly'))
import port as PT, fieldpart as FP, lib
import sumcell as SU


def r(x, n=5): return [round(float(v), n) for v in np.asarray(x).reshape(-1)]


def replay(part, m, seed):
    rng = np.random.default_rng(seed); st = FP.CloudStrip([None, part, None], m, rng)
    # the strip's points: rebuild them with the same rng draws, recording positions (CloudStrip draws per slice: [rotation], jitter)
    rng = np.random.default_rng(seed); pts = []
    for i, p in enumerate([None, part, None]):
        n_even = max(1, int(round(PT.K * m)))
        if p is None:
            off = rng.uniform(0, 2 * np.pi); th = off + 2 * np.pi * np.arange(n_even) / n_even; rr = np.full(n_even, .6); zz = np.full(n_even, .5); bs = np.zeros(n_even)
        elif isinstance(p, FP.FieldPart):
            t, a, z, b = p.sample(PT.K * m, rng); th, rr, zz, bs = t.numpy(), a.detach().numpy(), z.detach().numpy(), b.detach().numpy()
        else:
            idx = np.repeat(np.arange(PT.K), int(round(m))) if m >= 1 else np.sort(rng.choice(PT.K, max(1, int(round(m * PT.K))), replace=False))
            th, rr, zz, bs = p['th'].numpy()[idx], p['r'].numpy()[idx], p['z'].numpy()[idx], p['base'].numpy()[idx]
        jit = 0.05 * rng.standard_normal((len(th), 3))
        for k in range(len(th)):
            pts.append(dict(s=i, th=float(th[k]), x=float(rr[k] * np.cos(th[k]) + jit[k, 0]), y=float(rr[k] * np.sin(th[k]) + jit[k, 1]),
                            z=float(i + zz[k] + jit[k, 2]), base=float(bs[k])))
    a, b = SU.arrows_seq(1, 60, np.random.default_rng(seed + 1)), SU.arrows_seq(1, 60, np.random.default_rng(seed + 2)); h = st.zeros(1); out = []
    with torch.no_grad():
        for t in range(60):
            h, ar = st.step(h, torch.stack([a[:, t], b[:, t]], 1)); out.append(r(ar[0, 1]))
    return dict(m=m, pts=[{k: round(v, 6) if isinstance(v, float) else v for k, v in q.items()} for q in pts], a=r(a[0]), b=r(b[0]), out=out)


def main():
    c = dict(K=PT.K, REACH=PT.REACH, ALPHA=PT.ALPHA, CENTRES=r(PT.CENTRES), BW=PT.BW)
    shelf, field = {}, {}
    for s in (1, 2, 3):
        p = lib.load(f'sum_avg_s{s}'); shelf[s] = dict(r=r(p['r']), th=r(p['th']), z=r(p['z']), base=r(p['base']), B=r(p['B']), G=r(p['G']), A=float(p['A']))
        f = FP.load(f'fsum_L1H3_s{s}'); field[s] = dict(H=f.H, L=f.L, rc=r(f.rc), zc=r(f.zc), bc=r(f.bc), phi=r(f.phi), B=r(f.B), G=r(f.G), A=float(f.A))
    rep = dict(shelf=replay(lib.load('sum_avg_s1'), 0.5, 11), field=replay(FP.load('fsum_L1H3_s1'), 0.5, 12))
    scores = {}
    for s in (1, 2, 3):
        for kind, nm in (('shelf', f'sum_avg_s{s}'), ('field', f'fsum_L1H3_s{s}')):
            fn = f'{HERE}/results/fieldpart/test_{nm}.json'
            if os.path.exists(fn): scores[f'{kind}{s}'] = json.load(open(fn))['rows']
    os.makedirs(f'{HERE}/../docs/density', exist_ok=True)
    open(f'{HERE}/../docs/density/density_parts.js', 'w').write('window.DENSITY_PARTS=' + json.dumps(dict(consts=c, shelf=shelf, field=field, replay=rep, scores=scores)) + ';\n')
    print('wrote docs/density/density_parts.js')


if __name__ == '__main__':
    main()
