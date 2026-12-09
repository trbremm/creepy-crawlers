"""Field adders for the fruit-fly toy (docs/fly/), log 2026-12-09 integration. Nothing is trained here.
Per seed: shelf field part fsum_L1H3_s<seed> (library/fieldpart.py) sampled as a CloudStrip [F, part, F] at density 1 and 2 (rng 1000 + seed),
written as sparse link lists in fly/export_js.py's adder format, plus 60 ticks of random held arrows and the Python answers to check the JS.
  python fly/export_field.py    -> docs/fly/fly_field.js     (check: node fly/field_check.js)"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import export_js as X
F = X.F
import fieldpart as FPT


def cloud(seed, m):
    st = FPT.CloudStrip([None, FPT.load(f'fsum_L1H3_s{seed}'), None], m, np.random.default_rng(1000 + seed)); fw = st.fw.detach().numpy()
    d = dict(n=st.N, W=X.sparse(st.W), base=X.R(st.base.detach()), A=X.R(st.A.detach()), isf=st.isf.int().tolist(), sl=st.sl.tolist(),
             rd=X.R(st.rd.detach()), fa=X.R(fw[:, 0]), fb=X.R(fw[:, 1]))
    rng = np.random.default_rng(7); h = st.zeros(1); ins, outs = [], []
    a = b = np.zeros(2)
    with torch.no_grad():
        for t in range(60):
            if t % 6 == 0: a, b = rng.uniform(-0.5, 0.5, 2), rng.uniform(-0.5, 0.5, 2)
            h, ar = st.step(h, torch.tensor(np.stack([a, b]), dtype=torch.float32)[None]); ins.append([a.tolist(), b.tolist()]); outs.append(ar[0, 1].tolist())
    d['check'] = dict(ins=X.R(ins), outs=X.R(outs, 6)); return d


if __name__ == '__main__':
    out = dict(seeds={s: {k: cloud(s, float(k)) for k in ('1', '2')} for s in (1, 2, 3)}, source='fly/export_field.py from library/parts/fsum_L1H3_s*.pt (field parts)')
    path = os.path.join(HERE, '..', 'docs', 'fly', 'fly_field.js'); open(path, 'w').write('window.FLY_FIELD=' + json.dumps(out, separators=(',', ':')) + ';\n')
    print('wrote', path, os.path.getsize(path))
