"""The between-worlds instrument on real boards (owner RESEARCH 12-13 17:11).

For a compiled board, run K random input contexts; in each, twins where one input is nudged by delta at tick T0.
Measures, per nudged input:
  CD       context dependence: mean ||D_k - mean D|| / mean ||D_k|| over contexts (0 = one shared difference)
  align    mean cosine of each context's difference with the mean difference (1 = same direction, only its
           size changes with context, as saturation does; near 0 = sign depends on context, as a product does)
  gain     ||D(2 delta)|| / ||D(delta)||, averaged (2 for linear)
  persist  difference 4+ ticks after the nudge over the difference at its largest tick
  spread   outputs whose mean difference exceeds 10% of the largest
Boards run through `python -m volumes run` (standard library). Calibrations: sum and product of two inputs.
Run: python volumes/worlds_instrument.py [--contexts 120] [--json out]
"""
import argparse
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

BOARDS = {
    'relay (transmission)': 'volumes/boards/relay.json',
    'fly adders (senses)': 'volumes/boards/fly.json',
    'scan hold (memory)': 'volumes/boards/strip_libbug_scanhold.json',
    'scan override (choice)': 'volumes/boards/strip_libbug_scanover.json',
}
L, T0, R = 10, 2, 0.5


def build(path, out):
    subprocess.run([sys.executable, '-m', 'volumes', 'build', path, '--out', out], check=True, capture_output=True)


def board_inputs(path):
    d = json.loads(Path(path).read_text())
    return d['modules'][d['entry']]['inputs']


def flat(row):
    v = []
    for k in sorted(row):
        x = row[k]
        if isinstance(x, list):
            v.extend(float(a) for a in x)
        elif isinstance(x, bool):
            v.append(float(x))
        else:
            v.append(float(x))
    return v


def ports(row):
    out = []
    for k in sorted(row):
        out.extend([k] * (len(row[k]) if isinstance(row[k], list) else 1))
    return out


def value(typ, x, y):
    return [x, y] if typ.startswith('arrow') else x


def run_board(artifact, timelines):
    text = '\n'.join(json.dumps(r) for tl in timelines for r in tl + [None]) + '\n'
    text = text.replace('\nnull', '\nnull')
    r = subprocess.run([sys.executable, '-m', 'volumes', 'run', artifact], input=text, capture_output=True, text=True, check=True)
    rows = [json.loads(s) for s in r.stdout.splitlines() if s.strip()]
    return [rows[i * L:(i + 1) * L] for i in range(len(timelines))]


def measure_traces(base, nudged, nudged2):
    """base/nudged: list over contexts of arrays (L, outputs)."""
    D = np.array([n - b for b, n in zip(base, nudged)])[:, T0:, :]
    D2 = np.array([n - b for b, n in zip(base, nudged2)])[:, T0:, :]
    size = np.linalg.norm(D.reshape(len(D), -1), axis=1)
    mean = D.mean(axis=0)
    cd = float(np.linalg.norm((D - mean).reshape(len(D), -1), axis=1).mean() / max(size.mean(), 1e-12))
    flatD = D.reshape(len(D), -1)
    mflat = mean.reshape(-1)
    align = float(np.mean(flatD @ mflat / np.maximum(size * np.linalg.norm(mflat), 1e-12)))
    gain = float((np.linalg.norm(D2.reshape(len(D2), -1), axis=1) / np.maximum(size, 1e-12)).mean())
    per_tick = np.abs(D).mean(axis=(0, 2))
    persist = float(per_tick[4:].max() / max(per_tick.max(), 1e-12)) if len(per_tick) > 4 else 0.0
    per_out = np.abs(D).mean(axis=(0, 1))
    spread = int((per_out > 0.1 * per_out.max()).sum()) if per_out.max() > 1e-9 else 0
    return dict(CD=round(cd, 3), align=round(align, 3), gain=round(gain, 3), persist=round(persist, 3), spread=spread,
                size=float(size.mean()))


def calibration(K, delta, rng):
    out = {}
    for name, f in (('sum a+b', lambda a, b: a + b), ('product a*b', lambda a, b: a * b)):
        base, n1, n2 = [], [], []
        for _ in range(K):
            a = rng.uniform(-R, R, L)
            b = rng.uniform(-R, R, L)
            a1, a2 = a.copy(), a.copy()
            a1[T0] += delta
            a2[T0] += 2 * delta
            base.append(f(a, b)[:, None]); n1.append(f(a1, b)[:, None]); n2.append(f(a2, b)[:, None])
        out[name] = measure_traces(base, n1, n2)
    return out


def main():
    global R
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--contexts', type=int, default=120)
    ap.add_argument('--delta', type=float, default=0.02)
    ap.add_argument('--range', type=float, default=0.5, help='context inputs uniform in [-range, range]')
    ap.add_argument('--boards', nargs='*', help='subset of board names (substring match)')
    ap.add_argument('--json')
    a = ap.parse_args()
    R = a.range
    rng = np.random.default_rng(0)
    report = dict(calibration=calibration(a.contexts, a.delta, rng), boards={})
    for name, m in report['calibration'].items():
        print(f'{name:24} {m}')
    tmp = Path(tempfile.mkdtemp())
    for bname, path in BOARDS.items():
        if a.boards and not any(b in bname for b in a.boards):
            continue
        art = str(tmp / Path(path).name)
        build(path, art)
        ins = board_inputs(path)
        ctx = [[{k: value(t, *rng.uniform(-R, R, 2)) for k, t in ins.items()} for _ in range(L)] for _ in range(a.contexts)]
        base = run_board(art, ctx)
        names = ports(base[0][0])
        report['boards'][bname] = {}
        for inp, typ in ins.items():
            tl1, tl2 = [], []
            for c in ctx:
                for mult, tl in ((1, tl1), (2, tl2)):
                    c2 = [dict(r) for r in c]
                    v = c2[T0][inp]
                    c2[T0][inp] = [v[0] + mult * a.delta, v[1]] if isinstance(v, list) else v + mult * a.delta
                    tl.append(c2)
            n1, n2 = run_board(art, tl1), run_board(art, tl2)
            B = [np.array([flat(r) for r in tr]) for tr in base]
            m = measure_traces(B, [np.array([flat(r) for r in tr]) for tr in n1], [np.array([flat(r) for r in tr]) for tr in n2])
            report['boards'][bname][inp] = m
            print(f'{bname:24} nudge {inp:8} {m}')
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
