"""Energy analysis of one assembled creature (library/energy.py on energy/rigs.py). One process per creature (biped/board.py shadows
ribbon/board.py).
  CREATURE=fly   SEEDS=1,2,3 MS=1,2,3 WORLDS=500,501 python energy/analyze.py
  CREATURE=biped SEEDS=1,2,3 MS=1,2,3 WORLDS=900,901 python energy/analyze.py
  CREATURE=bug   SEEDS=1,2,3 BODIES=4,8   EYES=8,12,24 WORLDS=100000,100001 python energy/analyze.py
  -> energy/results/<creature>_<tag>.json  (one row per creature instance and world)
Per world: activity budget per volume, port arrow lengths, spectra and DC gains per volume, information flow (MI along the sensor chain,
transfer entropy between neighbouring ports, join SNR of every adder: delivered vs the exact sum), and twin runs (NUDGES times per world,
every source port nudged by DELTA for one tick, followed TWIN ticks). S=<json file> runs the fly / biped behind balanced join scales."""
import os, sys, json, time
import numpy as np
WORLDS_ENV = os.environ.pop('WORLDS', None) or os.environ.get('EWORLDS', '')   # popped: bug/bug.py reads WORLDS as one number at import
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rigs as R, energy as EN
from multiprocessing import Pool

CRE = os.environ.get('CREATURE', 'fly'); DELTA = float(os.environ.get('DELTA', '0.05')); TWIN = int(os.environ.get('TWIN', '200'))
NUDGES = int(os.environ.get('NUDGES', '6')); WORKERS = int(os.environ.get('WORKERS', '4')); SECS = float(os.environ.get('SECS', '0') or 0)
CHAINS = dict(fly=[('bear_h', 'eh'), ('bear_h', 'lean'), ('bear_h', 'level'), ('bear_h', 'steady'), ('bear_h', 'turn'), ('bear_v', 'ev'), ('bear_v', 'climb')],
              bug=[('bear', 'eye'), ('bear', 'steer'), ('bear', 'cord0'), ('bear', 'cordmid'), ('bear', 'cordlast')],
              biped=[('comv', 'place'), ('pitch', 'place'), ('pitch', 'stance')])
TE = dict(fly=[('eh', 'lean'), ('lean', 'level'), ('level', 'steady'), ('ev', 'climb'), ('eh', 'turn')],
          bug=[('eye', 'steer'), ('steer', 'cord0'), ('cord0', 'cordlast')], biped=[('place', 'swing'), ('place', 'stance'), ('swing', 'stance')])
SOURCES = dict(fly=['eh', 'ev', 'lean', 'level', 'steady', 'climb', 'turn'], bug=['eye', 'steer'], biped=['place', 'swing', 'knee', 'stance'])


def make(job):
    S = job.get('S')
    if CRE == 'fly': return R.FlyRig(job['seed'], job['m'], job['world'], S=S, secs=SECS or 20.0)
    if CRE == 'biped': return R.BipedRig(job['seed'], job['m'], job['world'], S=S, speed=job.get('speed', 0.4), secs=SECS or 10.0)
    return R.BugRig(job['ns'], job['bug'], job['seed'], job['N'], job['world'], secs=SECS or 60.0)


def ports_plus(r):
    p = r.ports(); p.update(r.truth())
    if CRE == 'bug':
        c = p['cord']; p['cord0'], p['cordmid'], p['cordlast'] = c[:1], c[len(c) // 2:len(c) // 2 + 1], c[-1:]
    if hasattr(r, 'adder_io'):
        a, b, o = r.adder_io(); p['_a'], p['_b'], p['_o'] = a, b, o
    return p


def join_snr(P, names):
    """per adder: delivered out(t) against the exact sum a(t - lag) + b(t - lag), lag 0..3 (best); relative RMS error and Gaussian bits"""
    a, b, o = P['_a'], P['_b'], P['_o']; out = {}
    for i, nm in enumerate(names):
        best = None
        for lag in range(0, 4):
            y = (a[:len(a) - lag, i] + b[:len(b) - lag, i]); d = o[lag:, i]; y, d = y[50:], d[50:]
            rel = float(np.sqrt(((d - y) ** 2).sum(-1).mean()) / (np.sqrt((y ** 2).sum(-1).mean()) + 1e-9))
            if best is None or rel < best[0]: best = (rel, lag, EN.gauss_mi(y, d), float(np.sqrt((y ** 2).sum(-1).mean())))
        out[nm] = dict(rel_err=round(best[0], 4), lag=best[1], bits=round(best[2], 3), rms_in=round(best[3], 4))
    return out


def one(job):
    t0 = time.time(); r = make(job); rec = EN.Recorder(r.vols(), keep=int(os.environ.get('KEEP', '200'))); rng = np.random.default_rng(job['world'] + 7)
    n_est = {'fly': int((SECS or 20.0) * 1000), 'biped': int((SECS or 10.0) / 0.002), 'bug': int((SECS or 60.0) / 0.05)}[CRE]
    nudge_at = set(np.linspace(n_est * 0.2, n_est * 0.8, NUDGES).astype(int).tolist()); twins = {}
    k = 0
    while not r.done():
        r.step(); rec.tick(ports_plus(r)); k += 1
        if k in nudge_at:
            for src in SOURCES[CRE]: twins.setdefault(src, []).append(EN.twin(r, src, DELTA, TWIN, rng))
    P = rec.arrays(); skip = min(200, len(next(iter(P.values()))) // 5)
    row = dict(job={k: v for k, v in job.items() if k != 'S'}, ticks=k, secs=round(time.time() - t0, 1))
    if CRE == 'fly': row['score'] = dict(eaten=r.eaten, crashes=r.crashes)
    elif CRE == 'biped': row['score'] = dict(fell=r.fell, up_s=round(r.w.t, 3), speed=round(float(np.mean(r.vs[len(r.vs) // 2:])) if r.vs else 0, 3))
    else: row['score'] = dict(eaten=r.eaten)
    row['budget'] = EN.budget(rec); row['ports'] = EN.port_budget({k: v for k, v in P.items() if not k.startswith('_')}, skip); row['spectra'] = EN.spectra(rec, 15)
    Q = {k: v[skip:] for k, v in P.items()}
    row['mi'] = {f'{x}->{y}': EN.best_lag_mi(Q[x], Q[y], range(0, 60 if CRE != 'bug' else 20)) for x, y in CHAINS[CRE] if x in Q and y in Q}
    row['te'] = {f'{x}->{y}': round(EN.gauss_te(Q[x], Q[y]), 4) for x, y in TE[CRE] if x in Q and y in Q}
    if '_a' in Q: row['join'] = join_snr(Q, R.FlyRig.PORTS[2:] if CRE == 'fly' else R.BipedRig.PORTS[:4])
    row['twin'] = {src: EN.summarize_twin(v, DELTA) for src, v in twins.items()}
    if os.environ.get('CURVES'):                                         # median |difference| / delta per tick, for the site's live view
        row['curves'] = {src: {p: np.round(np.median(np.array([t[p] for t in v]), 0) / DELTA, 4).tolist() for p in v[0]} for src, v in twins.items()}
    print(json.dumps(dict(job=row['job'], score=row['score'], secs=row['secs'])), flush=True)
    return row


def jobs():
    W = [int(w) for w in (WORLDS_ENV or '500,501').split(',')]; SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]
    S = json.load(open(os.environ['S'])) if os.environ.get('S') else None
    if CRE == 'bug':
        return [dict(seed=s, ns=ns, N=N, bug=os.environ.get('BUG', '2222'), world=w) for s in SEEDS for ns in map(int, os.environ.get('BODIES', '8').split(','))
                for N in map(int, os.environ.get('EYES', '12').split(',')) for w in W]
    out = []
    for s in SEEDS:
        for m in map(float, os.environ.get('MS', '1').split(',')):
            for w in W: out.append(dict(seed=s, m=m, world=w, S=(S.get(f's{s}_m{m:g}') if S else None)))
    return out


if __name__ == '__main__':
    J = jobs(); t0 = time.time()
    with Pool(WORKERS) as p: rows = p.map(one, J, chunksize=1)
    os.makedirs(f'{HERE}/results', exist_ok=True); fn = f'{HERE}/results/{CRE}{os.environ.get("ETAG", "")}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(dict(env={k: v for k, v in os.environ.items() if k in ('CREATURE', 'SEEDS', 'MS', 'WORLDS', 'BODIES', 'EYES', 'DELTA', 'TWIN', 'NUDGES', 'S', 'SECS', 'BUG')}, rows=rows),
              open(fn, 'w'), indent=0, default=float)
    print('wrote', fn, f'{time.time() - t0:.0f}s')
