"""Export the spider for the browser toy (docs/spider/): shelf parts and constants, and a Python reference run to check the JS against.
  python spider/export_js.py   -> docs/spider/parts.json (bearing_s1-3, steer_s1-3 ribbon modules; keep_avg_s* field-port cells)
                                  spider/results/js_ref_<keeper>.json (frame 1: every tick's eye, steer, feels, place)"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, HERE); sys.path.insert(0, LIB)
import web as W, lib, port as PT, glob


def part(p): return {k: (v.reshape(-1).tolist() if v.dim() < 2 else v.tolist()) if k != 'A' else float(v.reshape(())) for k, v in p.items()}


def export():
    keeps = os.environ.get('KEEPS', 'keep_c13_avg_s3,keep_c13_avg_s2,keep_c13_avg_s1,keep_avg_s2,keep_sum_s1').split(',')
    names = [f'bearing_s{s}' for s in (1, 2, 3)] + [f'steer_s{s}' for s in (1, 2, 3)] + keeps
    LABEL = {'keep_c13_avg_s3': 'KEEP seed 3 (on the shelf)', 'keep_c13_avg_s2': 'seed 2', 'keep_c13_avg_s1': 'seed 1 (fails)', 'keep_avg_s2': 'first school, seed 2',
             'keep_sum_s1': 'summed links (control)'}
    meta = {n: dict(scores=lib.meta(n).get('scores'), ready=lib.meta(n).get('ready'), label=LABEL.get(n, n)) for n in keeps}
    out = dict(consts=dict(K=PT.K, REACH=PT.REACH, ALPHA=PT.ALPHA, CENTRES=PT.CENTRES.tolist(), BW=PT.BW, FIELD_R=0.6, FIELD_Z=0.5, N_EYE=W.N_EYE,
                           V0=W.V0, TURN=W.TURN, D0=W.D0, LMAX=W.LMAX, FEEL_ANG=W.FEEL_ANG.tolist(), GAPMAX=W.GAPMAX, HUB_FREE=W.HUB_FREE, KA=W.KA, KD=W.KD, SETTLE=W.SETTLE),
               parts={n: part(lib.load(n)) for n in names}, keep_meta=meta, keep_order=keeps, source='spider/export_js.py from library/parts (bearing, steer: vision thread PR 36; keep: spider/keep_school.py)')
    os.makedirs(f'{HERE}/../docs/spider', exist_ok=True); path = f'{HERE}/../docs/spider/parts.json'
    data = json.dumps(out, separators=(',', ':'))
    with open(path, 'w') as f:
        f.write(data)
    with open(path[:-4]+'js', 'w') as f:
        f.write('window.SpiderParts='+data+';\n')
    print('wrote', path, os.path.getsize(path), 'bytes')
    return keeps


def reference(keeper, ticks=2500):
    import keep_eval as KE
    sp = W.Spider(W.frame(1), W.seer_factory('bearing_s1', 'steer_s1'), (W.keep_hand if keeper == 'hand' else (lambda: KE.keeper(lib.load(keeper), 1.0, None, keeper))),
                  np.random.default_rng(1), max_ticks=ticks)
    rec = []; mv = sp.move
    def move(s): rec.append(dict(t=sp.t, mode=sp.mode, s=float(s), p=sp.p.tolist(), th=float(sp.th))); mv(s)
    sp.move = move; sp.run(); path = f'{HERE}/results/js_ref_{keeper}.json'
    json.dump(dict(frame=W.frame(1).tolist(), th0=float(np.random.default_rng(1).uniform(0, 2 * np.pi)), ticks=rec), open(path, 'w')); print('wrote', path, len(rec), 'ticks')


if __name__ == '__main__':
    ks = export()
    for k in ['hand'] + ks[:int(os.environ.get('NREF', '1')) and 99]: reference(k, int(os.environ.get('TICKS', '12000')))
