"""Sleep balance of a creature's joins (log 2026-12-09 15:19): set each arrow adder's input scale from replayed traffic, no retraining.

Every adder of the fly and the biped sits behind a per-component input scale S (energy/rigs.py Scaled; biped Walk.S): out = part(S a, S b) / S,
the same law for an exact adder at any S. A trained part is precise only over some range of arrow lengths: too small and its own error
swamps the signal (a cold join), too large and its points saturate (a hot one). So:
  record  run the creature with its shelf wiring on CALIBRATION worlds and keep every adder's inputs (a, b) in the creature's own units
  sleep   at birth, each creature instance replays that traffic through its OWN adders (its own cloud at its density) at a grid of scales
          per component, and keeps the S with the smallest error against the exact a + b one tick late (the adder's own definition:
          no teacher from the task, no training, one number per adder component)
  eval    fresh worlds, shelf wiring against slept wiring
  CREATURE=fly   SEEDS=1,2,3 MS=0.5,1,2,3 python energy/balance.py record      (calibration worlds 400-402)
  CREATURE=fly   SEEDS=1,2,3 MS=0.5,1,2,3 ARMS=shelf,sleep W0=700 NWORLD=10 python energy/balance.py eval
  CREATURE=biped ... (calibration worlds 930-932 walking at 0.2/0.4/0.6; eval cases as biped/evaluate.py, W0=950)"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rigs as R
from multiprocessing import Pool

CRE = os.environ.get('CREATURE', 'fly'); WORKERS = int(os.environ.get('WORKERS', '4'))
GRID = [float(g) for g in os.environ.get('GRID', '0.25,0.35,0.5,0.7,1,1.4,2,2.8,4,5.6,8').split(',')]   # factors on the instance's current scale S0
REPLAY = int(os.environ.get('REPLAY', '4000'))                   # ticks of traffic replayed per calibration world
RES = os.path.join(HERE, 'results')
CAL_W = dict(fly=[400, 401, 402], biped=[930, 931, 932])


def tfile(seed, m): return f'{RES}/traffic_{CRE}_s{seed}_m{m:g}.npz'


# ------------------------------------------------------------------ record
def record_one(job):
    seed, m, w, sp = job; t0 = time.time()
    r = R.FlyRig(seed, m, w) if CRE == 'fly' else R.BipedRig(seed, m, w, speed=sp, secs=10.0)
    A, B = [], []
    while not r.done():
        r.step(); a, b, _ = r.adder_io()
        if CRE == 'biped': S = r.b.S; a, b = a / S, b / S                # back to the creature's own units
        A.append(a); B.append(b)
    print(f'record {CRE} s{seed} m{m} w{w}: {len(A)} ticks {time.time() - t0:.0f}s', flush=True)
    return (seed, m, w, np.array(A, np.float32), np.array(B, np.float32))


def record():
    SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]; MS = [float(v) for v in os.environ.get('MS', '1').split(',')]
    jobs = [(s, m, w, sp) for s in SEEDS for m in MS for w, sp in zip(CAL_W[CRE], (0.2, 0.4, 0.6))]
    with Pool(WORKERS) as p: out = p.map(record_one, jobs, chunksize=1)
    os.makedirs(RES, exist_ok=True)
    for s in SEEDS:
        for m in MS:
            rows = [o for o in out if o[0] == s and o[1] == m]
            np.savez_compressed(tfile(s, m), a=np.concatenate([o[3][200:200 + REPLAY] for o in rows]), b=np.concatenate([o[4][200:200 + REPLAY] for o in rows]),
                                seg=np.array([min(REPLAY, len(o[3]) - 200) for o in rows]))


# ------------------------------------------------------------------ sleep: pick scales on the instance's own adders
@torch.no_grad()
def sleep(strips, a, b, seg, clip=None, which=None, S0=None):
    """strips: the instance's adder strips (DenseStrip / CloudStrip, out slice 1); a, b [T, n, 2] traffic (creature units), seg = lengths of
    the concatenated worlds (state reset between them); S0 [n, 2] the wiring's own scales (the grid is GRID x S0).
    Returns S [n, 2] and the error table (rmse_at_1 = at S0)."""
    n = a.shape[1]; S0 = np.ones((n, 2)) if S0 is None else np.asarray(S0, float); S = S0.copy(); G = np.array(GRID); gx, gy = np.meshgrid(G, G, indexing='ij')
    report = {}
    for i in range(n):
        if which is not None and i not in which: continue
        cand = np.stack([gx.ravel() * S0[i, 0], gy.ravel() * S0[i, 1]], 1); Ct = torch.tensor(cand, dtype=torch.float32)   # [C, 2]
        st = strips[i]; err = torch.zeros(len(cand)); cnt = 0; t0 = 0
        for L in seg:
            ai = torch.tensor(a[t0:t0 + L, i]); bi = torch.tensor(b[t0:t0 + L, i]); t0 += L
            h = st.zeros(len(cand)); prev = None
            for t in range(L):
                fa, fb = Ct * ai[t], Ct * bi[t]
                if clip: fa, fb = fa.clamp(-clip, clip), fb.clamp(-clip, clip)
                h, ar = st.step(h, torch.stack([fa, fb], 1)); o = ar[:, 1] / Ct
                if prev is not None and t > 10: err += ((o - prev) ** 2).sum(-1); cnt += 1
                prev = (ai[t] + bi[t])[None].expand(len(cand), 2)
        e = (err / max(cnt, 1)).numpy(); k = int(e.argmin()); S[i] = cand[k]
        one = int(np.argmin(np.abs(cand - S0[i]).sum(1)))
        report[i] = dict(S=cand[k].tolist(), rmse=round(float(np.sqrt(e[k])), 5), rmse_at_1=round(float(np.sqrt(e[one])), 5),
                         rms_signal=round(float(np.sqrt(((a[:, i] + b[:, i]) ** 2).sum(-1).mean())), 5))
    return S, report


KGRID = [float(k) for k in os.environ.get('KGRID', '0.8,0.85,0.9,0.95,1,1.05,1.1,1.15,1.2').split(',')]


@torch.no_grad()
def sleep_heat(strips, a, b, seg, ticks=2000):
    """the HEAT version (log 2026-12-09, after the heat sweep): one scalar k on all links of each adder (its "temperature"), chosen so its
    replayed join error against a + b is smallest. Changes the part's links, not its wiring. Returns ks and the error table."""
    ks, rep = [], {}
    for i, st in enumerate(strips):
        W0 = st.W.clone(); errs = []
        for k in KGRID:
            st.W = W0 * k; e, c, t0 = 0.0, 0, 0
            for L in seg:
                n = min(L, ticks); ai = torch.tensor(a[t0:t0 + n, i]); bi = torch.tensor(b[t0:t0 + n, i]); t0 += L; h = st.zeros(1)
                for t in range(n):
                    h, ar = st.step(h, torch.stack([ai[t], bi[t]])[None])
                    if t > 10: e += float(((ar[0, 1] - ai[t - 1] - bi[t - 1]) ** 2).sum()); c += 1
            errs.append(e / max(c, 1))
        j = int(np.argmin(errs)); st.W = W0 * KGRID[j]; ks.append(KGRID[j])
        rep[i] = dict(k=KGRID[j], rmse=round(float(np.sqrt(errs[j])), 5), rmse_at_1=round(float(np.sqrt(errs[KGRID.index(1.0)])), 5))
    return ks, rep


def slept_rig(seed, m, w, **kw):
    """a creature instance whose adders have slept on the recorded traffic (its own cloud)"""
    d = np.load(tfile(seed, m))
    if CRE == 'fly':
        r = R.FlyRig(seed, m, w, **kw); S, rep = sleep(r.brain.A.inner.st, d['a'], d['b'], d['seg']); r.brain.A.S = S
    else:
        r = R.BipedRig(seed, m, w, **kw); S0 = r.b.S.copy()
        S, rep = sleep(r.A.st, d['a'], d['b'], d['seg'], clip=0.5, which=[0, 1, 2, 3], S0=S0); r.b.S = S
    return r, S, rep


# ------------------------------------------------------------------ eval
def cases():
    if CRE == 'fly': return [dict()]
    return ([dict(speed=v, push=None, target=None, secs=10.0) for v in (0.0, 0.4, 0.8)] +
            [dict(speed=0.6, push=(5.0, f, 0.1), target=None, secs=10.0) for f in (100, -100)] +
            [dict(speed=None, push=None, target=x, secs=12.0) for x in (2.0, 4.0)])


def eval_one(job):
    arm, seed, m, w, c = job; t0 = time.time(); S = rep = None
    kw = {} if CRE == 'fly' else dict(speed=c['speed'], target=c['target'], push=c['push'], secs=c['secs'])
    if arm == 'sleep': r, S, rep = slept_rig(seed, m, w, **kw)
    elif arm == 'heat' and CRE == 'fly':
        r = R.FlyRig(seed, m, w); d = np.load(tfile(seed, m)); S, rep = sleep_heat(r.brain.A.inner.st, d['a'], d['b'], d['seg'])
    elif CRE == 'fly': r = R.FlyRig(seed, m, w)
    else:
        r = R.BipedRig(seed, m, w, **kw)
        if arm == 'flat': r.b.S[:4] = 0.25                                      # PIN = 0: every adder at IN (log 2026-12-09 10:49)
    while not r.done(): r.step()
    row = dict(arm=arm, seed=seed, m=m, world=w, S=None if S is None else np.round(S, 3).tolist(), sleep=rep, secs=round(time.time() - t0, 1))
    if CRE == 'fly': row.update(eaten=r.eaten, crashes=r.crashes)
    else:
        s = r.w.senses(); row.update(c={k: v for k, v in c.items()}, fell=r.fell, dist=round(s['comx'] - r.x0, 3), speed=round(float(np.mean(r.vs[len(r.vs) // 2:])) if r.vs else 0.0, 3))
    print(json.dumps({k: v for k, v in row.items() if k != 'sleep'}), flush=True); return row


def evaluate():
    ARMS = os.environ.get('ARMS', 'shelf,sleep').split(','); SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]
    MS = [float(v) for v in os.environ.get('MS', '1').split(',')]; W0 = int(os.environ.get('W0', '700' if CRE == 'fly' else '950')); NW = int(os.environ.get('NWORLD', '10' if CRE == 'fly' else '2'))
    jobs = [(a, s, m, W0 + w, c) for s in SEEDS for m in MS for w in range(NW) for c in cases() for a in ARMS]
    t0 = time.time()
    with Pool(WORKERS) as p: rows = p.map(eval_one, jobs, chunksize=1)
    fn = f'{RES}/balance_{CRE}{os.environ.get("ETAG", "")}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(dict(grid=GRID, replay=REPLAY, rows=rows), open(fn, 'w'), indent=0, default=float); print('wrote', fn, f'{time.time() - t0:.0f}s')
    summary(rows)


def summary(rows):
    from collections import defaultdict
    G = defaultdict(list)
    for r in rows: G[(r['arm'], r['seed'], r['m'])].append(r)
    for k in sorted(G):
        rs = G[k]
        if CRE == 'fly': print(k, f"fruit {np.mean([r['eaten'] for r in rs]):.1f} crashes {sum(r['crashes'] for r in rs)} ({len(rs)} worlds)")
        else:
            up = np.mean([not r['fell'] for r in rs]); sp = {v: np.mean([r['speed'] for r in rs if r['c']['speed'] == v and r['c']['push'] is None and not r['fell']] or [np.nan]) for v in (0.0, 0.4, 0.8)}
            mk = [abs(r['dist'] - r['c']['target']) for r in rs if r['c']['target'] is not None and not r['fell']]
            print(k, f'up {up:.2f} speed@0/.4/.8 ' + '/'.join(f'{v:.2f}' for v in sp.values()) + f' mark miss {np.median(mk) if mk else np.nan:.2f} ({len(rs)} runs)')


if __name__ == '__main__':
    {'record': record, 'eval': evaluate}[sys.argv[1]]()
