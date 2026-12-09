"""Fresh-world tests of a biped board (log 2026-12-09). Gains from a gain school file; adders exact, or the shelf parts at densities.
  JOB=stand GAINS=biped/results/gains_stand_s1.json python biped/evaluate.py      -> biped/results/eval_<job><TAG>.json
Stand: pushes of 0, +-50, +-100, +-150 N for 0.1 s at t = 3 s; 8 s worlds. Walk: commanded 0.5, 0.8, 1.1 m/s, 10 s, and pushes of
+-100 N at 5 s while walking at 0.8. Fresh world seeds (900+), never used in a school."""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run as RN

JOB = os.environ.get('JOB', 'stand'); NWORLD = int(os.environ.get('NWORLD', '5')); WORKERS = int(os.environ.get('WORKERS', '4'))
ADDERS = os.environ.get('ADDERS', 'exact,part').split(','); SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]
MS = [float(m) for m in os.environ.get('MS', '0.5,1,2,3').split(',')]
GAINS = os.environ.get('GAINS', '').split(',') if os.environ.get('GAINS') else [None]


def cases():
    if JOB == 'stand': return [dict(push=(3.0, f, 0.1) if f else None, speed=None, secs=8.0, f=f) for f in (0, 50, -50, 100, -100, 150, -150)]
    return ([dict(push=None, speed=v, secs=10.0, f=0, target=None) for v in (0.0, 0.4, 0.8)] +
            [dict(push=(5.0, f, 0.1), speed=0.6, secs=10.0, f=f, target=None) for f in (100, -100)] +
            [dict(push=None, speed=None, secs=12.0, f=0, target=x) for x in (2.0, 4.0)] +
            # STILL=1: shoves while told to stand (cmd 0), the case the first board always lost backward
            ([dict(push=(5.0, f, 0.1), speed=0.0, secs=10.0, f=f, target=None, still=1) for f in (100, -100, 150, -150)]
             if os.environ.get('STILL') == '1' else []))


def one(a):
    gfile, adder, seed, m, w, c = a
    g = json.load(open(gfile))['gains'] if gfile else None
    r, _ = RN.episode(JOB, adder, seed, m, w, c['secs'], c['push'], g, speed=c['speed'], target=c.get('target'))
    r.update(gains=os.path.basename(gfile) if gfile else 'default', push_N=c['f'], cmd=c['speed'], target=c.get('target'), still=c.get('still', 0)); return r


def main():
    jobs = []
    for gf in GAINS:
        for adder in ADDERS:
            for seed in (SEEDS if adder == 'part' else [0]):
                for m in (MS if adder == 'part' else [1.0]):
                    for w in range(NWORLD):
                        for c in cases(): jobs.append((gf, adder, seed, m, int(os.environ.get('W0', '900')) + w, c))
    t0 = time.time()
    with Pool(WORKERS) as p: rows = p.map(one, jobs, chunksize=2)
    out = f'{HERE}/results/eval_{JOB}{os.environ.get("TAG", "")}.json'; json.dump(rows, open(out, 'w'), indent=0)
    # summary: share of worlds still up at the end, by gains x adder x seed x m (and by push)
    from collections import defaultdict
    S = defaultdict(list)
    for r in rows: S[(r['gains'], r['adder'], r['seed'], r['m'])].append(r)
    for k, rs in S.items():
        up = np.mean([not r['fell'] for r in rs]); bypush = defaultdict(list)
        for r in rs: bypush[('still ' if r.get('still') else '') + str(r['push_N'])].append(not r['fell'])
        if JOB == 'stand': extra = ''
        else:
            sp = {v: np.mean([r['speed'] for r in rs if r['cmd'] == v and r['push_N'] == 0 and not r.get('still') and not r['fell']] or [np.nan]) for v in (0.0, 0.4, 0.8)}
            mk = [abs(r['dist'] - r['target']) for r in rs if r['target'] is not None and not r['fell']]
            extra = (' speed@0/.4/.8 ' + '/'.join(f'{v:.2f}' for v in sp.values()) + f" mark miss {np.median(mk) if mk else np.nan:.2f} m ({len(mk)} up of {sum(r['target'] is not None for r in rs)})"
                     + f" alt {np.mean([r['alt'] for r in rs]):.2f}")
        print(k, f'up {up:.2f}', ' '.join(f'{f}:{np.mean(v):.1f}' for f, v in sorted(bypush.items())), extra)
    print('wrote', out, f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
