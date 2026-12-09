"""School 3 of the fruit fly, v3 (log 2026-12-09): the wiring gains for gusts by a GRID, after ES failed (v1: noise moved the gains; v2:
stopped by a machine restart after 5 of 21 iterations, its scores swinging from -43 to +2 between world sets). Two gains only, the two that
set how hard the fly fights a push: GH (haltere rate into the steady adder) and GF (optic flow into the lean adder), each x 0.5, 0.75, 1,
1.5, 2 of the 12-09 gains: 25 cells, every cell scored on the SAME 16 training worlds (900-915, 20 s, GUST 0.3) on the stand-in board
(exact adders, perfect eye). Score = fruit - 2 x crashes. Resumable: one line per cell in fly/results/gaingrid.jsonl.
  python fly/gaingrid.py       -> fly/results/gaingrid.jsonl, fly/results/gains_grid.json (the best cell, as GAINS= for fly.py)"""
import os, sys, json, itertools
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fly as F
MUL = [0.5, 0.75, 1.0, 1.5, 2.0]; WORLDS = list(range(900, 916)); GUSTV = 0.3; SECS = 20.0
OUT = f'{HERE}/results/gaingrid.jsonl'; BASE = dict(F.W)


def cell(args):
    mh, mf, w = args; F.W.update(BASE); F.W['GH'] = BASE['GH'] * mh; F.W['GF'] = BASE['GF'] * mf; F.GUST = GUSTV
    r, _ = F.world(F.make('exact', 1, 1.0, 'perfect', 0), w, SECS); return dict(mh=mh, mf=mf, world=w, eaten=r['eaten'], crashes=r['crashes'])


def main():
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT): r = json.loads(l); done.add((r['mh'], r['mf'], r['world']))
    todo = [(mh, mf, w) for mh, mf in itertools.product(MUL, MUL) for w in WORLDS if (mh, mf, w) not in done]
    print(f'{len(done)} done, {len(todo)} to do', flush=True)
    with Pool(int(os.environ.get('PROCS', '4'))) as pool, open(OUT, 'a') as f:
        for r in pool.imap_unordered(cell, todo): f.write(json.dumps(r) + '\n'); f.flush()
    rows = [json.loads(l) for l in open(OUT)]; tab = {}
    for r in rows: tab.setdefault((r['mh'], r['mf']), []).append(r['eaten'] - 2 * r['crashes'])
    best = max(tab, key=lambda k: np.mean(tab[k]))
    for mh in MUL: print(f'GH x{mh:<4}', ' '.join(f'{np.mean(tab[(mh, mf)]):6.2f}' for mf in MUL), flush=True)
    print('best', best, np.mean(tab[best]), 'start', np.mean(tab[(1.0, 1.0)]))
    g = dict(BASE); g['GH'] = BASE['GH'] * best[0]; g['GF'] = BASE['GF'] * best[1]
    json.dump(dict(ver='grid', gains=g, best=dict(mh=best[0], mf=best[1], score=float(np.mean(tab[best]))), start_score=float(np.mean(tab[(1.0, 1.0)])),
                   table={f'{k[0]}_{k[1]}': float(np.mean(v)) for k, v in tab.items()}, worlds=WORLDS, gust=GUSTV, secs=SECS), open(f'{HERE}/results/gains_grid.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
