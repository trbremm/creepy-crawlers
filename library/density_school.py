"""Relay school with density and jitter in training (normalization audit, LOG 2026-12-08 14:52). The shelf relay (library/school.py) is schooled
on one exact set of 16 points per slice; the density sweep (library/density.py) showed it breaks when its points are copied, thinned or moved
by 0.02-0.05. Here each batch is a different sampling of the same part: m copies per point (m in 0.5, 0.75, 1, 2, 3; m < 1 keeps a random
share), every copy jittered by SIGMA, 0-3 field joins as the shelf school.
  ARM=norm  links divided by m (a mean: the density-aware rule)
  ARM=raw   links summed (as trained parts are), the same augmentation: is the augmentation alone enough?
  ARM=norm SEED=1 python library/density_school.py -> library/parts/relay_dens_<arm>_s<seed>.{pt,json} (not ready: experimental),
                                                      library/results/density_school_<arm>_s<seed>.json (scores: the same sweep as density.py)"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('JOB', 'relay')
import density as DN, school as SC, lib, port as PT
ARM, SEED, STEPS = os.environ.get('ARM', 'norm'), int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '4000'))
MS = [0.5, 0.75, 1.0, 2.0, 3.0]


def run(p, kinds, x, m, norm, rng, noise=0.0):
    st = DN.DenseStrip([None if k == 'F' else p for k in kinds], m, norm, rng); B, T = x.shape; h = torch.zeros(B, st.N)
    prev = torch.zeros(B, len(kinds), 2); out = []; joins = [i for i in st.fidx if i > 0]
    for t in range(T):
        f = torch.stack([torch.stack([x[:, t], torch.zeros(B)], 1)] + [prev[:, i - 1] for i in joins], 1)
        h, prev = st.step(h, f)
        if noise: h = h + noise * torch.randn_like(h)
        out.append(prev[..., 0])
    return torch.stack(out, 1)


def main():
    from cord import line
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED); net = SC.Part(SEED); norm = ARM == 'norm'
    opt = torch.optim.Adam(net.parameters(), lr=0.01); hist = []; t0 = time.time(); NSEG = 12
    for step in range(1, STEPS + 1):
        k = int(rng.integers(0, 4)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
        kinds = SC.chain_kinds(np.diff([0] + cuts + [NSEG]).tolist()); T = len(kinds) + SC.WARM + 60; x = line(32, T, rng)
        m = float(rng.choice(MS)); Y, mk = SC.chain_design(x, kinds); out = run(net.part(), kinds, x, m, norm, rng, PT.NOISE)
        di = [i for i, kk in enumerate(kinds) if kk == 'P']; loss = (((out - Y) ** 2) * mk[None])[:, :, di].sum() / (mk[:, di].sum() * 32)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'{ARM} s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); rows = []
    with torch.no_grad():
        rows.append(dict(m=1.0, sigma=0.0, draw=0, n12=DN.relay(p, 12, 1.0, norm, np.random.default_rng(0)), n24=DN.relay(p, 24, 1.0, norm, np.random.default_rng(1))))
        for m in [0.5, 0.75, 1.0, 2.0, 3.0]:
            for dr in range(2):
                DN.JIT1 = 1; r0 = np.random.default_rng(1000 * dr + int(10 * m))
                rows.append(dict(m=m, sigma=DN.SIGMA, draw=dr, n12=DN.relay(p, 12, m, norm, r0), n24=DN.relay(p, 24, m, norm, np.random.default_rng(1000 * dr + int(10 * m) + 1))))
                print(json.dumps(rows[-1]), flush=True)
    res = dict(arm=ARM, seed=SEED, steps=STEPS, ms=MS, sigma=DN.SIGMA, hist=hist, rows=rows, secs=round(time.time() - t0))
    json.dump(res, open(f'{HERE}/results/density_school_{ARM}_s{SEED}.json', 'w'), indent=1)
    lib.save(f'relay_dens_{ARM}_s{SEED}', p, dict(kind='chain', job='relay', seed=SEED, port=lib.CHAIN_PORT, ready=False,
             runtime=f'library/density.py DenseStrip (norm={norm}); NOT the plain port.Strip when norm', experimental='density audit, LOG 2026-12-08 14:52',
             school=dict(script='library/density_school.py', env=dict(ARM=ARM, SEED=SEED), steps=STEPS, slices=12, signal='as relay, plus density m in 0.5-3 and jitter 0.05 per batch'),
             scores={f"m{r['m']}_sig{r['sigma']}_d{r['draw']}": dict(n12=r['n12']['followed'], n24=r['n24']['followed']) for r in rows}))


if __name__ == '__main__':
    main()
