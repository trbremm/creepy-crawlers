"""Export every trained one-number-per-point ribbon volume (modadd_*_D1_*, twistadd_inv_*) for docs/volume/ribbon.html.
  python volumes_export.py -> docs/volume/ribbon_data.js
Per volume: the 16 learned points of a slice (radius, angle, height within the slice), and per point its bias, how much it takes in of
bit a and of bit b, and how much it adds to the answer; the shared distance curve (4 bands, B) and axis curve (G); test results."""
import os, sys, json, glob
os.environ.setdefault('D', '1')
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2
rd = lambda t, k=4: np.round(np.asarray(t, dtype=float), k).tolist(); out = []
def add(f, group, task, geo, seam, axis, seed, res, label=None):
    sd = torch.load(f, map_location='cpu')['state']
    if sd['B'].shape[-1] != 1: return
    ex = {}; js = json.load(open(res)) if res and os.path.exists(res) else None
    if js:
        t = js['test']; ex = {str(n): round(float(t[str(n)] if not isinstance(t[str(n)], dict) else t[str(n)]['S']['exact'] if 'S' in t[str(n)] else t[str(n)]['exact']), 3) for n in (8, 16, 32, 64, 128)}
    if js and 'start' in js: st0 = dict(r0=rd(js['start']['r']), th0=rd(np.array(js['start']['th']) % (2 * np.pi)), z0=rd(js['start']['z']))   # designed layouts (layout.py)
    else: st = W2.Vol(seed).state_dict(); st0 = dict(r0=rd(torch.sigmoid(st['r_raw'])), th0=rd(st['th'] % (2 * np.pi)), z0=rd(torch.sigmoid(st['z_raw'])))   # where the points started (same seed)
    out.append(dict(**st0, id=os.path.basename(f)[:-3], group=group, task=task, geo=geo, seam=seam, axis=axis, seed=seed, exact=ex, label=label,
                    r=rd(torch.sigmoid(sd['r_raw'])), th=rd(sd['th'] % (2 * np.pi)), z=rd(torch.sigmoid(sd['z_raw'])), bias=rd(sd['bias'][:, 0]),
                    ga=rd(sd['gin'][:, 0, 0]), gb=rd(sd['gin'][:, 0, 1]), ro=rd(sd['ro'][:, 0]), B=rd(sd['B'].reshape(-1)), G=rd(sd['G'].reshape(-1)), A=round(float(sd['A'].reshape(-1)[0]), 4)))
for geo in ('cyl_loop', 'cyl_open', 'torus'):
    for a in (1, 0):
        for s in (1, 2, 3):
            f = f'{HERE}/runs/modadd_{geo}_D1_A{a}_s{s}.pt'
            if os.path.exists(f): add(f, 'Wrap-around addition (2^n - 1), other clone', 'wrap', geo, 'none', a, s, f'{HERE}/results/modadd_{geo}_D1_A{a}_s{s}.json')
for seam in ('seam_half', 'seam_mirror', 'none', 'open'):
    for s in (1, 2, 3):
        f = f'{HERE}/runs/twistadd_inv_{seam}_s{s}.pt'
        if os.path.exists(f): add(f, 'Inverted carry (2^n + 1)', 'inv', 'cyl_open' if seam == 'open' else 'cyl_loop', seam if seam.startswith('seam') else 'none', 1, s, f'{HERE}/results/twistadd_inv_{seam}_s{s}.json')
NAMES = dict(spread='spread start', surface='ring start', clusters='4-group start', axis='near-axis start')
for lay in ('spread', 'surface', 'clusters', 'axis', 'seed1', 'seed2', 'seed3'):
    for s in (1, 2, 3):
        f = f'{HERE}/runs/layout_{lay}_s{s}.pt'
        if os.path.exists(f): add(f, 'Designed starting layouts', 'inv', 'cyl_loop', 'seam_half', 1, s, f'{HERE}/results/layout_{lay}_s{s}.json',
                                  label=f"{NAMES.get(lay, 'start of seed ' + lay[4:])}, weights seed {s}")
C = dict(K=W2.K, REACH=W2.REACH, BW=W2.BW, CENTRES=rd(W2.CENTRES))
open(f'{HERE}/../docs/volume/ribbon_data.js', 'w').write('window.RIBBON = ' + json.dumps(dict(const=C, volumes=out), separators=(',', ':')) + ';\n'); print(len(out), 'volumes')
for v in out:
    r, th, z = np.array(v['r']), np.array(v['th']), np.array(v['z'])
    p = lambda R, T, Z: np.stack([R * np.cos(T), R * np.sin(T), Z], 1); mv = np.linalg.norm(p(r, th, z) - p(np.array(v['r0']), np.array(v['th0']), np.array(v['z0'])), axis=1)
    print(f"moved: median {np.median(mv):.2f} max {mv.max():.2f}  ", end=''); print(f"{v['id']:32s} exact128 {v['exact'].get('128', '-')}  r {np.round(np.sort(r), 2).tolist()}  z spread {z.std():.2f}  |readout|>0.3: {int((np.abs(v['ro']) > 0.3).sum())}")
