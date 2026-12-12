"""Export the shelf effort cells (effort_lp94_s1..3, biped/effort_cell.py) for the browser toys (log 2026-12-09 effort into fatigue).
Each field cell is baked ONCE at 1x (library/fieldpart.bake: 16 points at even angles, no jitter) and run as the plain 1x strip
[F, P, P]; its calibration probe scale (hold +-.5 for 150 ticks) and a reference run (Python outputs on a fixed input) go with it.
  python biped/export_effort_js.py   -> docs/style/effortcell.js   (check: node docs/style/effortcell_test.js)"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (os.path.join(ROOT, 'library'), os.path.join(ROOT, 'decide')): sys.path.insert(0, p)
import fieldpart as FP, port as PT
import importlib.util as _iu
_sp = _iu.spec_from_file_location('decide_export', os.path.join(ROOT, 'decide', 'export_js.py')); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m)
strip, R = _m.strip, _m.R


def one(k):
    fp = FP.load(f'effort_lp94_s{k}'); p = FP.bake(fp); import density as DN; DN.KEEP_HEAR = False; st = DN.DenseStrip([None, p, p], 1.0, True, np.random.default_rng(0))
    run = lambda us: [float(ar[0, 1, 0]) for ar in _run(st, us)]
    top = [abs(run([u] * 150)[-1]) for u in (0.5, -0.5)]; scale = 0.5 / max(0.2, float(np.mean(top)))
    rng = np.random.default_rng(5); u = np.clip(np.repeat(rng.uniform(-.6, .6, 12), 25) + 0.05 * rng.standard_normal(300), -.5, .5)
    return dict(strip=strip(st, 1), scale=round(scale, 6), ref_u=R(u, 6), ref_y=R(run(list(u)), 6))


def _run(st, us):
    h = st.zeros(1); out = []
    with torch.no_grad():
        for u in us: h, ar = st.step(h, torch.tensor([[[u, 0.0]]], dtype=torch.float32)); out.append(ar)
    return out


if __name__ == '__main__':
    D = {k: one(k) for k in (1, 2, 3)}; D['ALPHA'] = PT.ALPHA
    out = os.path.join(ROOT, 'docs', 'style', 'effortcell_parts.js')
    open(out, 'w').write('globalThis.EFFORT_PARTS=' + json.dumps(D, separators=(',', ':')) + ';\nif (typeof module !== "undefined") module.exports = globalThis.EFFORT_PARTS;\n')
    print('wrote', out, os.path.getsize(out) // 1024, 'KB', {k: D[k]['scale'] for k in (1, 2, 3)})
