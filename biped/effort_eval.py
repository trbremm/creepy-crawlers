"""Fresh-ramp tests of the effort layer (log 2026-12-09 effort). Worlds 950+ (never in a school). A ramp from x = 1 m of SLOPES degrees,
loads 0 and 8 kg, command 0.6 m/s, 14 s. Arms: none (old board), hand (the effort law from a gain school file), part (the trained effort cell
EPART seed at the board's density), loop (a shelf adder in a loop). Adders: exact or the shelf parts (seed = arm seed) at density m.
  EARMS=none,hand,part ADDERS=exact,part MS=0.5,1,2,3 EGAINS=biped/results/effort_gains_s1.json python biped/effort_eval.py
-> biped/results/effort_eval<TAG>.json (one row per run) and a summary table printed."""
import os, sys, json, time, math
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import effort_gains as EG

SLOPES = [float(s) for s in os.environ.get('SLOPES', '-8,-4,0,3,5,6').split(',')]; LOADS = [float(s) for s in os.environ.get('LOADS', '0,8').split(',')]
NWORLD = int(os.environ.get('NWORLD', '3')); W0 = int(os.environ.get('W0', '950')); CMD = float(os.environ.get('CMD', '0.6')); SECS = float(os.environ.get('SECS', '14'))
ARMS = os.environ.get('EARMS', 'none,hand').split(','); ADDERS = os.environ.get('ADDERS', 'exact').split(','); MS = [float(m) for m in os.environ.get('MS', '1').split(',')]
SEEDS = [int(s) for s in os.environ.get('SEEDS', '1,2,3').split(',')]; EGAINS = os.environ.get('EGAINS', f'{HERE}/results/effort_gains_s1.json')
WORKERS = int(os.environ.get('WORKERS', '4'))


def one(a):
    arm, adder, seed, m, w, sl, ld = a
    eg = json.load(open(EGAINS))['gains']
    part = os.environ.get('EPART', 'effort_lp94_s{seed}').format(seed=seed) if arm == 'part' else None
    os.environ['LOOPSEED'] = str(seed)
    r, fr = EG.episode(eg, w, sl, ld, CMD, adder=adder, seed=seed, m=m, kind=arm, secs=SECS, record=25, part=part)
    on = [f['comx'] for f in fr if f['comx'] > 1.5]; Es = [f['E'] for f in fr]
    # speed on the ramp: distance covered after the body passes 1.5 m, over the time it took
    ts = [f['t'] for f in fr if f['comx'] > 1.5]
    vr = (on[-1] - on[0]) / (ts[-1] - ts[0]) if len(on) > 20 else float('nan')
    return dict(arm=arm, adder=adder, seed=seed, m=m, world=w, slope=sl, load=ld, up=r['up_s'] >= SECS - 1e-6, dist=r['dist'], v_ramp=round(vr, 3),
                reached=bool(r['dist'] > 4.0), E_end=round(float(np.mean(Es[-20:])) if Es else 0.0, 3), speed=r['speed'])


def main():
    jobs = []
    for arm in ARMS:
        for adder in ADDERS:
            for seed in (SEEDS if (adder == 'part' or arm in ('part', 'loop')) else [0]):
                for m in (MS if adder == 'part' else [1.0]):
                    for w in range(W0, W0 + NWORLD):
                        for sl in SLOPES:
                            for ld in LOADS: jobs.append((arm, adder, seed, m, w, sl, ld))
    t0 = time.time()
    with Pool(WORKERS) as p: R = p.map(one, jobs, chunksize=1)
    path = f'{HERE}/results/effort_eval{os.environ.get("TAG", "")}.json'; json.dump(dict(egains=EGAINS, cmd=CMD, secs=SECS, rows=R), open(path, 'w'), indent=0)
    print('wrote', path, len(R), 'runs', f'{time.time() - t0:.0f}s')
    summary(R)


def summary(R):
    keys = sorted(set((r['arm'], r['adder'], r['m']) for r in R))
    print('arm adder m | ' + ' | '.join(f'{s:+g}°' for s in SLOPES) + ' | (v on ramp, m/s; mean over worlds, loads, seeds; falls)')
    for k in keys:
        rows = [r for r in R if (r['arm'], r['adder'], r['m']) == k]; cells = []
        for s in SLOPES:
            q = [r for r in rows if r['slope'] == s]; v = [r['v_ramp'] for r in q if r['up'] and r['v_ramp'] == r['v_ramp']]
            cells.append(f"{np.mean(v) if v else float('nan'):+.2f} f{sum(not r['up'] for r in q)}/{len(q)}")
        print(' '.join(map(str, k)), '|', ' | '.join(cells))


if __name__ == '__main__':
    main()
