"""Field-port version of tentport_es.py (generated from it, 2026-12-08: owner "run the field"): the bend cells of tentfield.py, same ES.
Original docstring:
Fine-tune the port bend cell on the outcome (owner 2026-12-08: as few hand-written parts as possible). The copied cell
(tentport.py, TAG _trk) holds 64-75% on 16 segments when the port is on at once, but 82-93% when an outside, hand-set delay switches the
port on 0.4 s into the grab (LOG 2026-12-08 07:22). The delay sits after the touch is over, so it is the bend cell's timing, not the
touch part's. Here the copied cell is evolved (ES, all 408 numbers) on held, with the port ON AT ONCE and no clock: can it learn to wait,
or whatever else the delay gave, by itself?
  SEED=1 python tentport_es.py es        -> runs/tfield_bend_<s>_es.pt, results/feel/tfield_es_<s>.json
  python tentport_es.py boards            -> results/feel/tfield_boards_es.json   (all 9 sender x receiver pairs; at once and 0.4 s late)
Score per episode as tentglue: held 1 + caught 0.5 + touching at the end 0.2 - launched 1. Trained on 12 and 16 segments, the designed
port from the true touch with noise 0.05 (as in copying); 24 segments and the senders' ports are tests only."""
import os, sys, json, time
os.environ.setdefault('TAG', '_trk')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentport as T0, tentfield as TF, tentcomb as C, tentfeel as F, torch


class T:   # the field-port versions of what tentport_es.py uses
    Net, PortCell, Schedule, spot, _held, OUT = TF.Net, TF.RingCell, T0.Schedule, TF.field_spot, T0._held, T0.OUT
    sender_port = staticmethod(TF.sender_field)
E = os.environ.get
OUT = T.OUT
ETAG = E('ETAG', '')   # '_2' (2026-12-08 retry): sigma 0.005, 12 touches per size, best kept on a fixed check set (CHECK=1)


def vec(net): return torch.cat([q.detach().flatten() for q in net.parameters()]).numpy().astype(np.float64)


def setv(net, v):
    i = 0
    for q in net.parameters(): k = q.numel(); q.data.copy_(torch.from_numpy(v[i:i + k].reshape(q.shape)).float()); i += k


def _score(args):
    v, n, p, nseed = args; torch.set_num_threads(1); C.set_n(n); net = T.Net(); setv(net, v); rng = np.random.default_rng(nseed)
    r = F.episode(p, T.PortCell(net, T.Schedule(n, T.spot(n, p)), noise=0.05, rng=rng))
    return float(r['held']) + 0.5 * float(r['caught']) + 0.2 * float(r['touching_end']) - float(r['launched'])


def es():
    from multiprocessing import Pool
    seed = int(E('SEED', '1')); net = T.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{seed}.pt')); th = vec(net); npar = len(th)
    gens, pop, sig, lr, K = int(E('GENS', '40')), int(E('POP', '12')), float(E('SIG', '0.02')), float(E('ESLR', '0.01')), int(E('K', '6'))
    sizes = [int(x) for x in E('SIZES', '12,16').split(',')]; rng = np.random.default_rng(seed + 777); m = np.zeros(npar); v2 = np.zeros(npar); hist = []; t0 = time.time()
    print(json.dumps(dict(seed=seed, npar=npar, gens=gens, pop=pop, sig=sig, K=K, sizes=sizes)), flush=True)
    CHECK = int(E('CHECK', '0')); CHK_EVERY = int(E('CHK_EVERY', '5'))
    chk = [(n, p) for n in sizes for p in C.touches(n, int(E('NCHECK', '30')), 130_000 + n)]   # fixed check set, never used for the gradient
    def check(pool, v): return float(np.mean(pool.map(_score, [(v, n, p, 50_000 + j) for j, (n, p) in enumerate(chk)])))
    with Pool(int(E('PROCS', '1'))) as pool:
        if CHECK: c0 = check(pool, th); best = (c0, th.copy(), -1); print(json.dumps(dict(check0=c0)), flush=True)
        for g in range(gens):
            jobs0 = [(n, p) for n in sizes for p in C.touches(n, K, 120_000 + 1000 * seed + 10 * g + n)]
            eps = rng.standard_normal((pop, npar)); cands = [th + sig * e for e in eps] + [th - sig * e for e in eps] + [th]
            sc = np.array(pool.map(_score, [(c, n, p, 9_000 + g * 100 + j) for c in cands for j, (n, p) in enumerate(jobs0)])).reshape(len(cands), -1).mean(1)
            rk = np.argsort(np.argsort(sc[:-1])) / (2 * pop - 1) - 0.5; gr = (rk[:pop] - rk[pop:]) @ eps / (pop * sig)
            m = 0.9 * m + 0.1 * gr; v2 = 0.999 * v2 + 0.001 * gr ** 2; th = th + lr * (m / (1 - 0.9 ** (g + 1))) / (np.sqrt(v2 / (1 - 0.999 ** (g + 1))) + 1e-8)
            hist.append(dict(gen=g, centre=float(sc[-1]), mean=float(sc[:-1].mean()), max=float(sc[:-1].max())))
            if CHECK and ((g + 1) % CHK_EVERY == 0 or g == gens - 1):
                c = check(pool, th); hist[-1]['check'] = c
                if c > best[0]: best = (c, th.copy(), g)
            print(json.dumps(hist[-1]), f'{time.time() - t0:.0f}s', flush=True)
            setv(net, th); torch.save(net.state_dict(), f'{HERE}/runs/tfield_bend_{seed}_es{ETAG}.pt')
        if CHECK: setv(net, best[1]); torch.save(net.state_dict(), f'{HERE}/runs/tfield_bend_{seed}_es{ETAG}_best.pt')
    json.dump(dict(seed=seed, sig=sig, K=K, pop=pop, gens=gens, hist=hist, best_check=best[0] if CHECK else None, best_gen=best[2] if CHECK else None, check0=c0 if CHECK else None, seconds=round(time.time() - t0)), open(f'{OUT}/tfield_es_{seed}{ETAG}.json', 'w'), indent=1)


def _board(args):
    n, b = args; C.set_n(n); torch.set_num_threads(1); ps = C.touches(n, int(E('NTEST', '300')), 77_700 + n); out = {}; late = int(0.4 / F.DTT)
    for tag in ('trk', 'es'):
        net = T.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tfield_bend_{b}{("_es" + E("BTAG", "")) if tag == "es" else ""}.pt'))
        if tag == 'es': out['es_port_true'] = T._held(ps, lambda i: T.PortCell(net, T.Schedule(n, T.spot(n, ps[i]))))
        for g in (1, 2, 3):
            Q = T.sender_port(n, g, ps)
            if tag == 'es': out[f'es_school_{g}'] = T._held(ps, lambda i: T.PortCell(net, T.Schedule(n, Q[i])))
            out[f'{tag}_school_{g}_late'] = T._held(ps, lambda i: T.PortCell(net, T.Schedule(n, Q[i], on=late))) if tag == 'es' else None
        out = {k: v for k, v in out.items() if v is not None}
    return f'n{n}_b{b}', out


def boards():
    from multiprocessing import Pool
    with Pool(int(E('PROCS', '4'))) as pool: res = dict(pool.map(_board, [(n, b) for n in (16, 24) for b in (1, 2, 3)]))
    for k, v in res.items(): print(k, json.dumps({a: round(x['held'], 3) for a, x in v.items()}), flush=True)
    json.dump(res, open(f'{OUT}/tfield_boards_es{E("BTAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__' and len(sys.argv) > 1:
    {'es': es, 'boards': boards}[sys.argv[1]]()
