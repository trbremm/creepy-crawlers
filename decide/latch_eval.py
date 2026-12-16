"""Paired meadow test of the rest latch arms (log 2026-12-12 21:34): the same fresh worlds, the same board and senses, only the latch differs.
  SEED=1 BOARDS=hand,dial LATCHES=hand,bit,cmp:compare_g4_avg_s{k},none MS=0.5,1,2,3 WORLDS=256 python decide/latch_eval.py
-> decide/results/latch_eval_s<seed><TAG>.json: per board x density x latch the means, and per-world paired differences against the
   'bit' arm (the ring bit with hand comparators, the arm being replaced; else LATCHES[0]). Eye and hold seeds = SEED (as evaluate.py's EYESEED).
   An arm may set env vars read when the board is built: 'bit|HMEAL=1'; REF names the paired arm.
   DRIVES=chain counts hunger and fatigue with decide/integrator.py (the env is read by every board)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import evaluate as EV
SEED, TAG = int(os.environ.get('SEED', '1')), os.environ.get('TAG', '')
BOARDS = os.environ.get('BOARDS', 'hand,dial').split(',')
LATCHES = [x.format(k=SEED) for x in os.environ.get('LATCHES', 'hand,bit,cmp:compare_g4_avg_s{k},none').split(',')]
MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]; WORLDS = int(os.environ.get('WORLDS', '256'))
KEYS = ('points', 'eaten', 'caught', 'starved', 'exhausted_s', 'life')


def main():
    t0 = time.time(); worlds = list(range(9000, 9000 + WORLDS)); out = dict(seed=SEED, worlds=f'9000-{9000 + WORLDS - 1}', latches=LATCHES, rows=[])
    for board in BOARDS:
        for m in MS:
            per = {}
            for lt in LATCHES:
                kind, *envs = lt.split('|')                 # an arm may set env too: 'bit|HMEAL=1' (read when the board is built)
                for kv in envs: os.environ[kv.split('=')[0]] = kv.split('=')[1]
                os.environ['LATCH'] = kind; per[lt] = EV.evaluate(board, m, worlds, seed=SEED)
                for kv in envs: os.environ.pop(kv.split('=')[0])
            ref = per[os.environ.get('REF', 'bit' if 'bit' in per else LATCHES[0])]['points']
            for lt in LATCHES:
                r = per[lt]; d = r['points'] - ref
                row = dict(board=board, m=m, latch=lt, **{k: round(float(np.mean(r[k])), 4) for k in KEYS if k in r},
                           d_points=round(float(d.mean()), 4), d_sem=round(float(d.std(ddof=1) / np.sqrt(len(d))), 4))
                out['rows'].append(row); print(json.dumps(row), f'{time.time() - t0:.0f}s', flush=True)
    os.makedirs(f'{HERE}/results', exist_ok=True); json.dump(out, open(f'{HERE}/results/latch_eval_s{SEED}{TAG}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
