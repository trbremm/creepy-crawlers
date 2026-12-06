import os, sys, json, time
os.environ['NSEG'] = os.environ.get('NSEG', '16'); os.environ['DSET'] = '_n16'
sys.path[:0] = ['/tmp/tf/run', '/tmp/tf/stub', '/tmp/tf/src']
import numpy as np
from load import load_pt
import tentfeel as F, tentacle as tt, tenttouch as tc, tentcomb as C
sig = lambda x: 1 / (1 + np.exp(-x))
class Bend:
    def __init__(s, path): s.p = load_pt(path)
    def cell(s, I):
        net = s; fb = C.feel_b(I); st = dict(up=np.zeros((F.N, 3)), down=np.zeros((F.N, 3)))
        def ctl(W, own, P, t):
            z = np.zeros((1, 3)); above = np.concatenate([z, st['down'][:-1]], 0); below = np.concatenate([st['up'][1:], z], 0)
            X = np.concatenate([own, above, below, fb, np.ones((F.N, 1))], 1); o = np.tanh(np.tanh(X @ net.p['l1.weight'].T + net.p['l1.bias']) @ net.p['l2.weight'].T + net.p['l2.bias'])
            st['up'], st['down'] = o[:, 2:5], o[:, 5:8]; a = (o[:, :2] + 1) / 2; return np.concatenate([a[:, 0], a[:, 1]])
        return ctl
class Touch:
    def __init__(s, path): s.p = load_pt(path)
    def __call__(s, skin):        # skin (T, n, 16) -> where (n, 3), att (n), what (5), img (24, 24), h
        p = s.p; T, n, _ = skin.shape; h = np.zeros((n, 48)); z = np.zeros((1, 48)); H = 48
        for t in range(T):
            nb = np.concatenate([np.concatenate([z, h[:-1]], 0), np.concatenate([h[1:], z], 0)], 1); m = np.tanh(nb @ p['msg.0.weight'].T + p['msg.0.bias'])
            x = np.concatenate([skin[t], m], 1); gi = x @ p['cells.0.weight_ih'].T + p['cells.0.bias_ih']; gh = h @ p['cells.0.weight_hh'].T + p['cells.0.bias_hh']
            r = sig(gi[:, :H] + gh[:, :H]); zz = sig(gi[:, H:2 * H] + gh[:, H:2 * H]); nn_ = np.tanh(gi[:, 2 * H:] + r * gh[:, 2 * H:]); h = (1 - zz) * nn_ + zz * h
        w = h @ p['where.weight'].T + p['where.bias']; e = np.exp(w[:, 0] - w[:, 0].max()); att = e / e.sum(); pooled = (att[:, None] * h).sum(0)
        what = np.tanh(pooled @ p['what.0.weight'].T + p['what.0.bias']) @ p['what.2.weight'].T + p['what.2.bias']
        img = np.tanh(pooled @ p['imag.0.weight'].T + p['imag.0.bias']) @ p['imag.2.weight'].T + p['imag.2.bias']
        return w, att, what, img.reshape(24, 24)
def guess(touch, sk):
    w, att, what, img = touch(sk); k = int(w[:, 0].argmax()); return dict(seg=k, side=1 if w[k, 2] > 0 else -1, along=0.5, size=0.09, pshape=np.full(3, 1 / 3)), (w, att, what, img)
if __name__ == '__main__':
    n = 16; C.set_n(n); seed = int(sys.argv[1]); cnt = int(sys.argv[2]); ps = C.touches(n, 300, 77_700 + n)[:cnt]
    bend = Bend(f'/tmp/tf/w/bend_{seed}_8to16.pt'); touch = Touch(f'/tmp/tf/w/touch16_{seed}.pt'); rng = np.random.default_rng(seed + 900); G = []; t0 = time.time()
    for p in ps:
        sk, _ = tc.episode(n, tc.SHAPES[p['shape']], p['size'], p['rot'], p['seg'], p['along'], p['side'], rng.uniform(0.004, 0.025), rng=rng); G.append(guess(touch, sk.astype(np.float32))[0])
    ht = [F.episode(p, bend.cell(p))['held'] for p in ps]; hg = [F.episode(p, bend.cell(g))['held'] for p, g in zip(ps, G)]
    print('seed', seed, 'touches', cnt, 'held true %.3f guess %.3f | guess side right %.3f seg right %.3f | %.0fs' % (np.mean(ht), np.mean(hg), np.mean([g['side'] == p['side'] for g, p in zip(G, ps)]), np.mean([g['seg'] == p['seg'] for g, p in zip(G, ps)]), time.time() - t0))
