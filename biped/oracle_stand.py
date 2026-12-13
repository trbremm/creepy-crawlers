"""Perfect-, partial- and no-knowledge ablation for the upright toddler's shift-lift-recover (growth_support).

Frozen toddler-schooled gains (growth_toddler_s1-3, schooled with ideal senses), fresh starts 900000-900007 x
both sides, kick x3, sizes g = 0 (toddler), .5, 1 (adult). Only what the controller KNOWS changes:
  ideal    true COM relative to each foot and true COM velocity, every tick (the scaffold);
  late20   the same, 20 ms old;   late60  60 ms old;
  novel    true COM position, velocity unknown (set to 0);
  blind    COM relative to the feet frozen at the first tick, velocity 0: the same shift-lift script planned
           from perfect initial knowledge, run without feedback.
The servo, pelvis levelling and solver sole loads stay as in the scaffold.

    python -B biped/oracle_stand.py --out biped/results/oracle/stand.json
"""
import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from growth_support import episode, ideal_rel  # noqa: E402

R = Path(__file__).with_name('results')
ARMS = ('ideal', 'late20', 'late60', 'novel', 'blind')
SIZES = (0.0, 0.5, 1.0)
SEEDS = [900000 + i for i in range(8)]


class Known:
    def __init__(self, arm, body):
        self.arm, self.b = arm, body
        self.foot = {s: body.model.body(f'{s}_foot').id for s in ('left', 'right')}
        self.first = None
        lag = {'late20': 10, 'late60': 30}.get(arm, 0)  # ticks of 2 ms
        self.buf = deque(maxlen=lag + 1)

    def rel(self, body):
        r = ideal_rel(body, self.foot)
        if self.arm == 'blind':
            if self.first is None:
                self.first = r
            r = dict(self.first)
            r['v'] = r['v'] * 0
        elif self.arm == 'novel':
            r['v'] = r['v'] * 0
        elif self.arm.startswith('late'):
            self.buf.append(r)
            r = self.buf[0]
        return r


def job(args):
    arm, gs, g = args
    p = json.loads((R / f'growth_toddler_s{gs}.json').read_text())['params']
    res = [episode(g, p, s, side, kick=3.0, sense=lambda b, arm=arm: Known(arm, b))
           for s in SEEDS for side in ('right', 'left')]
    return dict(arm=arm, gains=gs, g=g, n=len(res), recovered=sum(r['recovered'] for r in res),
                lifted=sum(r['lifted'] for r in res), unloaded=sum(r['unloaded'] for r in res),
                survived_T=[r['survived_T'] for r in res])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    jobs = [(arm, gs, g) for arm in ARMS for gs in (1, 2, 3) for g in SIZES]
    rows = []
    with ProcessPoolExecutor(a.workers) as pool:
        for r in pool.map(job, jobs):
            rows.append(r)
            print(r['arm'], r['gains'], r['g'], 'recovered', r['recovered'], '/', r['n'], 'lifted', r['lifted'],
                  'unloaded', r['unloaded'], flush=True)
    with a.out.open('x') as fh:
        json.dump({'kick': 3.0, 'seeds': SEEDS, 'sides': ['right', 'left'], 'gains': 'growth_toddler_s{1,2,3}.json',
                   'rows': rows}, fh, indent=1)


if __name__ == '__main__':
    main()
