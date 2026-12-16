"""Talk to trace.mjs: the shipped worker, stepped with full internal state."""
import json, math, subprocess, random
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def worker():
    p = subprocess.Popen(['node', 'frankenbolt-dents/trace.mjs'], cwd=ROOT, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, text=True)
    sent = {'board': None}

    def call(board, saved, samples, core='seams', trace=False, **cut):
        q = dict(saved=saved, samples=samples, core=core, trace=trace, cut=cut)
        if sent['board'] is not board:
            q['board'] = board; sent['board'] = board
        print(json.dumps(q, allow_nan=False), file=p.stdin, flush=True)
        return json.loads(p.stdout.readline())
    try:
        yield call
    finally:
        p.stdin.close(); p.wait()


def samples(first, n, v=(0., 0.)):
    return [dict(t=round(i/10, 10), light=0, velocity=list(v), ports={}) for i in range(first, first+n)]


def birth(board, i, seed=16122026, eps=1e-6):
    rng = random.Random(seed+i)
    return dict(time=None, light=None, bend=[rng.uniform(-eps, eps) for _ in board['bonds']],
                activity=[0]*board['part']['weights']['n'], familiar=[0]*len(board['bonds']))


def vel(deg, speed=.05):
    a = math.radians(deg)
    return [round(speed*math.cos(a), 14), round(-speed*math.sin(a), 14)]


def heading(row):
    return (-math.degrees(row['heading'])) % 360


def gap(a, b):
    return abs((a-b+180) % 360-180)
