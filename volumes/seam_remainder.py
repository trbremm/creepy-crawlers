"""Seams that separate the product's remainder (owner 12-13 18:40).

1. Plane (volumes/products/plane_seam.json): half the sum of the two twists is (cos α cos β, sin α cos β); a seam on
   the down twist gives half the difference (−sin α sin β, cos α sin β). Four products from one pair of turns, read
   with exact plus and with the shelf adder; b's angle from the learned cell, a arrow at length AMP = 0.4.
2. Count in two digits (volumes/products/digits.json): b = (n + m/K)/K, n coarse ticks pass a, then m fine ticks pass
   a/K. Compared with one-digit counts (volumes/products/time.json) of K and K^2 ticks.
Run: python volumes/seam_remainder.py [--pairs 200] [--json volumes/results/seam_remainder.json]
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp())
AMP = 0.4


def build(board, name, params=None):
    d = json.loads(Path(board).read_text())
    if params:
        d['modules'][d['entry']]['parameters'].update(params)
    src, out = TMP / ('src_' + name), TMP / name
    src.write_text(json.dumps(d))
    subprocess.run([sys.executable, '-m', 'volumes', 'build', str(src), '--out', str(out)], check=True,
                   capture_output=True)
    return str(out)


def run(art, timelines):
    text = '\n'.join(json.dumps(r) for tl in timelines for r in tl + [None]) + '\n'
    r = subprocess.run([sys.executable, '-m', 'volumes', 'run', art], input=text, capture_output=True, text=True,
                       check=True)
    rows = [json.loads(s) for s in r.stdout.splitlines() if s.strip()]
    out, i = [], 0
    for tl in timelines:
        out.append(rows[i:i + len(tl)])
        i += len(tl)
    return out


def plane(pairs, T=10):
    art = build(HERE / 'products/plane_seam.json', 'plane_seam.json')
    tls = []
    for a, b in pairs:
        al = math.acos(a)
        tls.append([dict(a=[AMP * math.cos(al), AMP * math.sin(al)], b=b)] * T)
    outs = run(art, tls)
    sa = np.array([math.sqrt(1 - a * a) for a, _ in pairs])
    sb = np.array([math.sqrt(1 - b * b) for _, b in pairs])
    A, B = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
    truth = {'a b (sum x)': ('sum', 0, A * B), 'sqrt(1-a2) b (sum y)': ('sum', 1, sa * B),
             '-sqrt(1-a2) sqrt(1-b2) (seam x)': ('dif', 0, -sa * sb), 'a sqrt(1-b2) (seam y)': ('dif', 1, A * sb)}
    rep = {}
    for name, (kind, comp, tr) in truth.items():
        for adder in ('x', 'l'):
            got = np.array([[r[f'{kind}_{adder}'][comp] / AMP for r in o] for o in outs])
            rms = np.sqrt(((got - tr[:, None]) ** 2).mean(axis=0))
            ok = [t for t in range(T) if rms[t:].max() < 0.05]
            key = f'{name}, {"exact plus" if adder == "x" else "shelf adder"}'
            rep[key] = dict(rms_per_tick=[round(float(e), 4) for e in rms], settled_tick=ok[0] + 1 if ok else None,
                            rms_end=round(float(rms[-1]), 4))
            print(f'plane  {key:52} settled at tick {rep[key]["settled_tick"]}  rms end {rep[key]["rms_end"]}')
    return rep


def digits(pairs):
    rep = {}
    truth = np.array([a * b for a, b in pairs])
    for K in (3, 4, 6, 8):
        art = build(HERE / 'products/digits.json', f'digits{K}.json', {'inv_k': f'1/{K}'})
        tls = []
        for a, b in pairs:
            x = K * K * abs(b)
            q = math.floor(x + 0.5)          # b to 1/K^2, then split into two digits
            n, m = divmod(q, K)
            rows = [dict(a=a, coarse=int(t < n), finer=0, negative=int(b < 0)) for t in range(K)]
            rows += [dict(a=a, coarse=0, finer=int(t < m), negative=int(b < 0)) for t in range(K)]
            tls.append(rows)
        outs = run(art, tls)
        got = np.array([o[-1]['ab'] for o in outs])
        rep[f'two digits K={K}'] = dict(ticks=2 * K, rms=round(float(np.sqrt(((got - truth) ** 2).mean())), 4))
    for K in (6, 8, 9, 16, 36, 64):
        art = build(HERE / 'products/time.json', f'time{K}.json', {'inv_k': f'1/{K}'})
        tls = []
        for a, b in pairs:
            n = math.floor(K * abs(b) + 0.5)
            tls.append([dict(a=a, pos=int(t < n and b > 0), neg=int(t < n and b < 0)) for t in range(K)])
        outs = run(art, tls)
        got = np.array([o[-1]['ab'] for o in outs])
        rep[f'one digit K={K}'] = dict(ticks=K, rms=round(float(np.sqrt(((got - truth) ** 2).mean())), 4))
    for k, v in rep.items():
        print(f'count  {k:20} {v}')
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pairs', type=int, default=200)
    ap.add_argument('--json')
    a = ap.parse_args()
    rng = np.random.default_rng(0)
    pairs = [tuple(p) for p in rng.uniform(-0.95, 0.95, (a.pairs, 2))]
    report = dict(plane=plane(pairs), count=digits(pairs))
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
