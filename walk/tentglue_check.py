"""Reviewer's check of tentglue (PR #4): how much does the held rate rest on (a) the object being pinned until 5 s, (b) the clock input?
   python tentglue_check.py <who: scaf | es1 | es2 | es3> <mode: base | rel | clock> <val> [count]
   rel v   : the post lets go v seconds after the first touch (never later than 5 s); held is judged 2 s after letting go, as in the original
   clock v : the clock input is fixed at v for the whole episode (volume only)
   env SOFT=fric | soft | fricsoft : sliding friction 3 instead of 1, and / or slower, softer contact on arm and object (REVIEW 2026-12-06 18:05)"""
import os, sys, json, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
WALK = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, WALK)
import tentglue as G, numpy as np, torch
R = G.R; DTT = R.DTT; TICK = R.TICK; tt = R.tt
_feats = G.feats
SOFT = os.environ.get('SOFT', 'base'); _xml = tt.xml; _og = R.F.obj_geom
if SOFT != 'base':
    import re
    def fix(x):
        if 'fric' in SOFT: x = x.replace('friction="1 0.01 0.001"', 'friction="3 0.01 0.001"')
        if 'soft' in SOFT: x = re.sub(r'(<geom name="g\d+"[^>]*?)/>', r'\1 solref="0.08 1" solimp="0.5 0.9 0.02"/>', x)
        return x
    tt.xml = lambda *a, **k: fix(_xml(*a, **k))
    def og(*a, **k):
        g = _og(*a, **k)
        if 'fric' in SOFT: g = g.replace('/>', ' friction="3 0.01 0.001"/>') if 'friction' not in g else g.replace('friction="1 0.01 0.001"', 'friction="3 0.01 0.001"')
        if 'soft' in SOFT: g = g.replace('/>', ' solref="0.08 1" solimp="0.5 0.9 0.02"/>')
        return g
    R.F.obj_geom = og

def run(a):
    p, n, who, mode, val = a; torch.set_num_threads(1)
    if mode == 'clock':
        def f(W, own, P, t): x = _feats(W, own, P, t); x[:, -1] = val; return x
        G.feats = f
    else: G.feats = _feats
    W = R.World(p, n); T = W.T; nt = int(R.T_END / DTT); nd = int(R.T_DROP / DTT)
    if who == 'scaf': ctl = R.Switch(W, 1, 'true', 'wrap')
    else: net = G.Vol(); net.load_state_dict(torch.load(f'{WALK}/runs/tglue_{who[:2]}_{who[2:]}.pt')); net.eval(); ctl = G.Student(net, n)
    nseg = np.zeros(nt); z = np.zeros(nt); t1 = None; trel = nd
    for t in range(nt):
        if t == trel and not W.dropped: W.drop_post()
        own, P = W.senses(); act = ctl(W, own, P, t); T.step(act, np.zeros(n), TICK); W.hold()
        nseg[t] = len(W.contacts()); z[t] = T.d.xpos[W.ob][2]
        if t1 is None and nseg[t] > 0:
            t1 = t
            if mode == 'rel': trel = min(nd, t + 1 + int(round(val / DTT)))
    te = min(nt, trel + int(2.0 / DTT)); drop = W.z0 - z[te - 1]
    return dict(held=bool(drop < 0.10 and nseg[te - 10:te].max() > 0), touched=t1 is not None, t1=None if t1 is None else t1 * DTT, trel=trel * DTT,
                contact=float((nseg[trel:te] > 0).mean()), launched=bool(z.max() > tt.BASEZ + 0.1))

if __name__ == '__main__':
    who, mode, val = sys.argv[1], sys.argv[2], float(sys.argv[3]); count = int(sys.argv[4]) if len(sys.argv) > 4 else 100; n = int(os.environ.get('NSEG', '16'))
    ps = R.sample_objects(100, 31_000)[:count]; t0 = time.time()
    from multiprocessing import get_context
    with get_context('fork').Pool(int(os.environ.get('PROCS', '2'))) as pool: rs = pool.map(run, [(p, n, who, mode, val) for p in ps])
    out = dict(soft=SOFT, who=who, mode=mode, val=val, n=n, count=count, held=float(np.mean([r['held'] for r in rs])), touched=float(np.mean([r['touched'] for r in rs])),
               contact_after_release=float(np.mean([r['contact'] for r in rs])), t_first_touch=float(np.mean([r['t1'] for r in rs if r['t1'] is not None])),
               t_release=float(np.mean([r['trel'] for r in rs])), launched=float(np.mean([r['launched'] for r in rs])), secs=round(time.time() - t0))
    print(json.dumps(out), flush=True); open(f'{WALK}/results/feel/glue_check_reviewer' + ('' if SOFT == 'base' else '_contact') + '.jsonl', 'a').write(json.dumps(out) + '\n')
