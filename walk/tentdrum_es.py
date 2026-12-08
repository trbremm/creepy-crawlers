"""Mini school: fine-tune the field-port bend cell on the DRUM SKIN's field (2026-12-08, after LOG 23:21). Compounds on shelf parts:
the drum skin (tentskin_drum.py, frozen, 3 seeds) and the ES fine-tuned field bend cells (tfield_bend_<s>_es_2_best, the start).
Why: in feel-then-grab (LOG 23:21) the drum skin beats the old touch school when the port is on at once (88 vs 83%) but loses when it is
on 0.4 s late (90 vs 92%); the bend cells were fine-tuned on the designed field from the true touch, never on the drum skin's field.
Here the same ES (tentfield_es.py, ETAG _2 settings: sigma 0.005, 12 touches per size, best kept on a fixed check set) runs with the port
ON AT ONCE, fed the drum skin's field for each touch: skin seed drawn from 1-3 and spacing drawn log-uniform in 1.25-5 cm per touch (the
density rule: a field over spacings, not one tuned point), the skin's own press noise. Sizes 12 and 16; 24 and the 0.4 s late port are
tests only.
  SEED=1 PROCS=4 python tentdrum_es.py es  -> runs/tdrum_bend_<s>_es.pt (+ _best.pt), results/feel/tdrum_es_<s>.json
  PROCS=4 python tentdrum_es.py boards     -> results/feel/tdrum_boards.json (300 board touches per size, fresh: never used in ES)
"""
import os, sys, json, time, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('TAG', '_trk')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentskin_drum as D        # imports tentskin -> tentfeel before tentacle (muscle settings)
import tentskin as K, tentcomb as C, tentfeel as F, tentport as T, tentfield as TF, tentacle as tt, torch
E = os.environ.get
OUT = T.OUT
_SK = {}
# TIPS=1 (owner 2026-12-09: "the tips get the short end of the stick ... have them wrap around the tip"): touches anywhere from 0.2 m
# to the tip (segments 2-15 of 16), not only 0.2-1.2 m. In the arms-from-holes game 60% of first touches land on the last 3 segments and
# tip touches slip off 84 of 90 times (LOG 2026-12-09 00:17). Outputs get the tag _tip.
TIP = E('TIPS', '0') == '1'; TAG = '_tip' if TIP else ''
if TIP:
    _set_n = C.set_n
    def _set_n_tip(n): _set_n(n); F.SEGS = tuple(k for k in range(n) if 0.2 - 1e-9 <= k * F.SL)
    C.set_n = _set_n_tip


def skin(g):
    if g not in _SK: _SK[g] = D.load(g)
    return _SK[g]


def drum_field(n, p, g, S, rng):
    """the drum skin g's field per muscle segment for touch p at spacing S (press depth and noise from rng) -> (n, 2)"""
    sl = tt.LENGTH / n; X = [K.episode(S, p['shape'], p['size'], p['rot'], (p['seg'] + p['along']) * sl, p['side'], rng.uniform(0.004, 0.025), rng)]
    return K.to_segments(D.fields(skin(g), S, X), S, n)[0]


def vec(net): return torch.cat([q.detach().flatten() for q in net.parameters()]).numpy().astype(np.float64)


def setv(net, v):
    i = 0
    for q in net.parameters(): k = q.numel(); q.data.copy_(torch.from_numpy(v[i:i + k].reshape(q.shape)).float()); i += k


def _score(args):
    v, n, p, nseed = args; torch.set_num_threads(1); C.set_n(n); net = TF.Net(); setv(net, v); rng = np.random.default_rng(nseed)
    g = int(rng.integers(1, 4)); S = float(np.exp(rng.uniform(np.log(0.0125), np.log(0.05)))); Q = drum_field(n, p, g, S, rng)
    r = F.episode(p, TF.RingCell(net, T.Schedule(n, Q), noise=0.05, rng=rng))
    return float(r['held']) + 0.5 * float(r['caught']) + 0.2 * float(r['touching_end']) - float(r['launched'])


def es():
    from multiprocessing import Pool
    seed = int(E('SEED', '1')); net = TF.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{seed}_es_2_best.pt', weights_only=True)); th = vec(net); npar = len(th)
    gens, pop, sig, lr, Kt = int(E('GENS', '30')), int(E('POP', '12')), float(E('SIG', '0.005')), float(E('ESLR', '0.01')), int(E('K', '12'))
    sizes = [int(x) for x in E('SIZES', '12,16').split(',')]; rng = np.random.default_rng(seed + 777); m = np.zeros(npar); v2 = np.zeros(npar); hist = []; t0 = time.time()
    print(json.dumps(dict(seed=seed, npar=npar, gens=gens, pop=pop, sig=sig, K=Kt, sizes=sizes)), flush=True)
    chk = [(n, p) for n in sizes for p in C.touches(n, int(E('NCHECK', '30')), 130_000 + n)]   # fixed check set, never used for the gradient
    def check(pool, v): return float(np.mean(pool.map(_score, [(v, n, p, 50_000 + j) for j, (n, p) in enumerate(chk)])))
    with Pool(int(E('PROCS', '4'))) as pool:
        c0 = check(pool, th); best = (c0, th.copy(), -1); print(json.dumps(dict(check0=c0)), flush=True)
        for g in range(gens):
            jobs0 = [(n, p) for n in sizes for p in C.touches(n, Kt, 120_000 + 1000 * seed + 10 * g + n)]
            eps = rng.standard_normal((pop, npar)); cands = [th + sig * e for e in eps] + [th - sig * e for e in eps] + [th]
            sc = np.array(pool.map(_score, [(c, n, p, 9_000 + g * 100 + j) for c in cands for j, (n, p) in enumerate(jobs0)])).reshape(len(cands), -1).mean(1)
            rk = np.argsort(np.argsort(sc[:-1])) / (2 * pop - 1) - 0.5; gr = (rk[:pop] - rk[pop:]) @ eps / (pop * sig)
            m = 0.9 * m + 0.1 * gr; v2 = 0.999 * v2 + 0.001 * gr ** 2; th = th + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v2 / (1 - 0.999 ** (g + 1))) + 1e-8)
            hist.append(dict(gen=g, centre=float(sc[-1]), mean=float(sc[:-1].mean()), max=float(sc[:-1].max())))
            if (g + 1) % 5 == 0 or g == gens - 1:
                c = check(pool, th); hist[-1]['check'] = c
                if c > best[0]: best = (c, th.copy(), g)
            print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
            setv(net, th); torch.save(net.state_dict(), f'{HERE}/runs/tdrum_bend_{seed}_es{TAG}.pt')
        setv(net, best[1]); torch.save(net.state_dict(), f'{HERE}/runs/tdrum_bend_{seed}_es{TAG}_best.pt')
    json.dump(dict(seed=seed, sig=sig, K=Kt, pop=pop, gens=gens, hist=hist, best_check=best[0], best_gen=best[2], check0=c0, seconds=round(time.time() - t0)), open(f'{OUT}/tdrum_es_{seed}{TAG}.json', 'w'), indent=1)


def _board(args):
    n, b, tag, conds = args
    C.set_n(n); torch.set_num_threads(1); net = TF.Net()
    net.load_state_dict(torch.load(f'{HERE}/runs/' + (f'tdrum_bend_{b}_es_best.pt' if tag == 'new' else f'tfield_bend_{b}_es_2_best.pt'), weights_only=True))
    ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); late = int(0.4 / F.DTT); out = {}
    for c in conds:
        parts = c.split('_'); g = int(parts[0][4:]); S = float(parts[1][1:]); Q = D.skin_fields(n, g, ps, S); on = late if 'late' in parts else 0
        out[f'{tag}_{c}'] = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=on)))
    return f'n{n}_b{b}', out


def _tipboard(args):
    b, tag = args
    n = 16; C.set_n(n); torch.set_num_threads(1); net = TF.Net()
    net.load_state_dict(torch.load(f'{HERE}/runs/' + {'tip': f'tdrum_bend_{b}_es_tip_best.pt', 'old': f'tfield_bend_{b}_es_2_best.pt'}[tag], weights_only=True))
    ps = C.touches(n, int(E('NTEST', '300')), 88_800 + n); out = {}   # fresh touches anywhere from 0.2 m to the tip
    for g in (1, 2, 3):
        Q = D.skin_fields(n, g, ps, 0.025); r = T._held(ps, lambda i: TF.RingCell(net, T.Schedule(n, Q[i], on=0)))
        segs = np.array([p['seg'] for p in ps]); h = np.array(r['_h']); r['by_seg'] = {int(k): [int(h[segs == k].sum()), int((segs == k).sum())] for k in sorted(set(segs.tolist()))}
        out[f'{tag}_drum{g}'] = r
    return f'n16_b{b}', out


def tipboards():
    """TIPS=1: old (tfield_bend_<b>_es_2_best) and tip-schooled cells on 300 fresh touches from 0.2 m to the tip, 16 segments, drum skins
    1-3 at 2.5 cm, port at once. -> results/feel/tdrum_tipboards.json"""
    from multiprocessing import Pool
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_tipboard, [(b, t) for b in (1, 2, 3) for t in ('old', 'tip')]):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tdrum_tipboards.json', 'w'), indent=1)


def boards():
    """the fine-tuned cells ('new') on the 300 board touches: drum skins 1-3, at once and 0.4 s late; sizes 16
    and 24 (16 at 1.25 / 2.5 / 5 cm, 24 at 2.5 cm). The old cells' numbers at once are in tskindrum_boards.json, late on 16 in tskindrum_boards16late.json."""
    from multiprocessing import Pool
    jobs = []
    for n in (16, 24):
        for b in (1, 2, 3):
            Ss = (0.0125, 0.025, 0.05) if n == 16 else (0.025,)
            cs = [f'drum{g}_S{S}{x}' for S in Ss for x in ('', '_late') for g in (1, 2, 3)]
            for i in range(0, len(cs), 3): jobs.append((n, b, 'new', cs[i:i + 3]))
    res = {}
    with Pool(int(E('PROCS', '4'))) as pool:
        for k, v in pool.imap_unordered(_board, jobs):
            res.setdefault(k, {}).update(v); print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
            json.dump(res, open(f'{OUT}/tdrum_boards.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'es': es, 'boards': boards, 'tipboards': tipboards}[sys.argv[1]]()
