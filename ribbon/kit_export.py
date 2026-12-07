"""Export the 6 seamed loops (twistadd_inv_seam_<half|mirror>_s<1|2|3>) for the interactive seam page docs/volume/seams.html.
  python kit_export.py   -> docs/volume/seams_data.js  (weights + reference answers from Python, so the page can be checked against them)
The page runs the trained network itself (kit.py's geometry with any set of seams, modadd.run's dynamics, 3 settle steps per slice)."""
import os, sys, json
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wave2 as W2, modadd as MA, kit as KT
rd = lambda t, k=6: np.round(np.asarray(t, dtype=float), k).tolist()
out = dict(const=dict(K=W2.K, REACH=W2.REACH, BW=W2.BW, ALPHA=W2.ALPHA, CENTRES=rd(W2.CENTRES)), volumes=[])
with torch.no_grad():
    for kind in ('seam_half', 'seam_mirror'):
        for seed in (1, 2, 3):
            net = W2.Vol(seed); net.load_state_dict(torch.load(f'{HERE}/runs/twistadd_inv_{kind}_s{seed}.pt')['state']); sd = net.state_dict()
            v = dict(id=f'{kind}_{seed}', kind=kind, seed=seed, r=rd(torch.sigmoid(sd['r_raw'])), th=rd(sd['th']), z=rd(torch.sigmoid(sd['z_raw'])),
                     B=rd(sd['B'].reshape(4)), G=rd(sd['G'].reshape(4)), A=float(sd['A'].reshape(-1)[0]), bias=rd(sd['bias'][:, 0]), gin=rd(sd['gin'][:, 0, :]), ro=rd(sd['ro'][:, 0]), c=float(sd['c'][0]), ref=[])
            rng = np.random.default_rng(seed)
            for n, joins in ((8, [0]), (8, []), (12, [3, 4]), (16, [0, 5, 11])):               # reference answers from Python for the page check
                KT.OP['kind'], KT.OP['joins'] = kind, joins; x, _ = MA.batch(rng, 3, n); lg = MA.run(net, x, n, [3 * n])[0]
                v['ref'].append(dict(n=n, joins=joins, a=x[..., 0].tolist(), b=x[..., 1].tolist(), logits=rd(lg, 4)))
            out['volumes'].append(v)
os.makedirs(f'{HERE}/../docs/volume', exist_ok=True)
open(f'{HERE}/../docs/volume/seams_data.js', 'w').write('window.SEAMS = ' + json.dumps(out, separators=(',', ':')) + ';\n'); print('wrote', len(out['volumes']), 'volumes')
