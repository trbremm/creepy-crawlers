"""Slow (integral) feedback on FELT pressure for the kneeling toddler's third palm lift (follows felt_palm.py).

Fast feedback on touch pressure fails: the toddler's own push first shows up in its pressure with the WRONG
sign for ~80 ms (pushing the hips away from the planted side presses the planted contacts harder), so any
gain strong enough to matter shakes the loop. Here the correction is built up slowly instead:
    u(t) = Ki * integral of (felt - felt_ref), felt low-passed with tau = 0.4 s,
along the script's own shift direction from 6.5 s (0.4 s fade-in). felt is 'share' ((planted - lifting) touch
load / body weight, palm + knee zones) or 'cop' (felt pressure centre); felt_ref is start 6741's own trace.

    python -B biped/felt_palm_slow.py screen --out dev.jsonl            # 6741/6743/6747 x mirrors, Ki grid
    python -B biped/felt_palm_slow.py test --pairs share:2 cop:40 --out test.jsonl   # held-out + fresh 6901-6920
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import felt_palm as F  # noqa: E402

TAU = 0.4
GRID = {'share': (.5, 1., 2., 4.), 'cop': (5., 10., 20., 40.)}
DEV = (6741, 6743, 6747)
TEST = (6811, 6813, 6817) + tuple(range(6901, 6921))
REF = None


def job(a):
    sig, ki, seed, flip = a
    r = F.run(seed, flip, sig, 0., REF, tau=TAU, ki=ki)
    r.update(ki=ki, tau=TAU)
    return r


def main():
    global REF
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=('screen', 'test'))
    ap.add_argument('--pairs', nargs='+', default=['share:2', 'cop:40'], help='test: signal:Ki')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    REF = F.run(6741, False, record=True, tau=TAU)[1]
    if a.mode == 'screen':
        jobs = [(s, k, seed, f) for s, ks in GRID.items() for k in ks for seed in DEV for f in (False, True)]
    else:
        pairs = [(p.split(':')[0], float(p.split(':')[1])) for p in a.pairs]
        jobs = [(s, k, seed, f) for s, k in pairs for seed in TEST for f in (False, True)]
    with a.out.open('x') as fh, ProcessPoolExecutor(a.workers, initializer=_init, initargs=(REF,)) as pool:
        for r in pool.map(job, jobs):
            print(json.dumps(r), file=fh, flush=True)
            print(r['signal'], r['ki'], r['seed'], r['flip'], r['passed'], r['first_violation'], r['mean_abs_u'], flush=True)


def _init(ref):
    global REF
    REF = ref


if __name__ == '__main__':
    main()
