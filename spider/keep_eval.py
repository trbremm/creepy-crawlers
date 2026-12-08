"""Closed-loop test of KEEP parts (LOG 2026-12-08 23:39): the same radii (hand pick + shelf Seer) on fresh frames, then the capture spiral by
the hand teacher or by a shelf KEEP part at density m (DenseStrip, links divided by m, copies jittered 0.05; m = 1 is the plain port.Strip).
  PARTS=keep_avg_s1 MS=0.5,1,2,3 FRAMES=500-509 python spider/keep_eval.py -> spider/results/keep_eval_<parts>.json"""
import os, sys, json, time, copy
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'library'); sys.path.insert(0, HERE); sys.path.insert(0, LIB)
import web as W, lib, port as PT, density as DN
torch.set_num_threads(1); DN.KEEP_HEAR = False


class Stop(Exception): pass


def keeper(p, m, rng, name=''):
    meta = lib.meta(name) if name else {}; LAY, OUTS = (meta['port']['slots'], meta['port']['out_slices']) if 'port' in meta else (['F', 'P', 'P'], [1])
    slots = [None if s == 'F' else p for s in LAY]; st = PT.Strip(slots) if m == 1 else DN.DenseStrip(slots, m, True, rng); h = [st.zeros(1)]
    @torch.no_grad()
    def go(f):
        h[0], ar = st.step(h[0], torch.tensor([[[float(f[0]), float(f[1])]]])); return float(ar[0, OUTS[0], 0])
    return go


def radii(fs):
    sp = W.Spider(W.frame(fs), W.seer_factory(), lambda: (lambda f: (_ for _ in ()).throw(Stop())), np.random.default_rng(fs))
    try: sp.run()
    except Stop: pass
    return sp


def main():
    a, b = os.environ.get('FRAMES', '500-509').split('-'); frames = range(int(a), int(b) + 1); MS = [float(v) for v in os.environ.get('MS', '0.5,1,2,3').split(',')]
    parts = os.environ.get('PARTS', 'hand').split(','); rows = []; t0 = time.time()
    for fs in frames:
        base = radii(fs)
        for name in parts:
            for m in ([1.0] if name == 'hand' else MS):
                sp = copy.deepcopy(base); rng = np.random.default_rng(fs * 10 + int(10 * m))
                sp.keep = W.keep_hand() if name == 'hand' else keeper(lib.load(name), m, rng, name)
                sp.run(); r = dict(part=name, m=m, frame=fs, **W.measure(sp)); rows.append(r)
                print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), f'{time.time() - t0:.0f}s', flush=True)
    out = f"{HERE}/results/keep_eval_{os.environ.get('TAG', '_'.join(parts))}.json"; json.dump(rows, open(out, 'w'), indent=1); print('wrote', out)


if __name__ == '__main__':
    main()
