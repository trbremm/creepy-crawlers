"""Three ways to pay for a product a*b on compiled boards (owner 12-13 17:54-17:58).

"Multiplication doesn't work because it is a jump in time" / "An electric transformer does that" /
"I wonder if the imaginary plane could help". Boards in volumes/products/ (geometry ops only, plus the shelf
field adder fsum_L1H3_s1 as a learned second read-out); the learned plane is volumes/boards/strip_glue.json.

  time   b arrives as a count of K*|b| firing ticks; a switch lets +-a into an accumulator; read acc/K
  mixer  carrier flag on for a share (1+b)/2 of the ticks; switch passes a or -a (diode ring); leaky mean over K
  plane  a, b arrive as unit phases (cos alpha, sin alpha); twist A by B and by mirrored B, add, halve: x = a b
  glue   the shelf number-to-angle cell turns g into an angle, then the same twists with the learned adder

Measures, over random a, b in [-1, 1]: rms error per tick, ticks to reach rms < 0.05, and the between-worlds
instrument (volumes/worlds_instrument.py: CD, align) for a nudge of a.
Run: python volumes/products.py [--pairs 200] [--json volumes/results/products.json] [--page docs/volume/products_data.js]
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worlds_instrument import measure_traces  # noqa: E402

HERE = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp())


def build(board, out, params=None):
    d = json.loads(Path(board).read_text())
    if params:
        mod = d['modules'][d['entry']]
        mod['parameters'].update(params)
    src = TMP / ('src_' + Path(out).name)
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


def phase(x):
    al = math.acos(max(-1., min(1., x)))
    return [math.cos(al), math.sin(al)]


def count_flags(b, K, T):
    """time board: pos/neg fire on the first round(K|b|) ticks."""
    n = math.floor(K * abs(b) + 0.5)   # half rounds up, as the page's Math.round
    return [dict(pos=int(t < n and b > 0), neg=int(t < n and b < 0)) for t in range(T)]


def carrier(b, K, T):
    """mixer: on for round(K (1+b)/2) of every K ticks, spread evenly (first-order sigma-delta)."""
    share, acc, out = math.floor(K * (1 + b) / 2 + 0.5) / K, 0., []
    for _ in range(T):
        acc += share
        on = acc >= 1 - 1e-9
        acc -= on
        out.append(int(on))
    return out


AMP = {'amp': 1.0}   # length of the arrow a rides on (plane, glue); the shelf adder was schooled on 0-0.5 (L03)


def timelines(kind, a, b, K, T):
    amp = AMP['amp']
    if kind == 'time':
        return [dict(a=a, **f) for f in count_flags(b, K, T)]
    if kind == 'mixer':
        return [dict(a=a, c=c) for c in carrier(b, K, T)]
    if kind == 'plane':
        return [dict(A=[amp * v for v in phase(a)], B=phase(b))] * T
    if kind == 'glue':   # g = b, heading = (a, sqrt(1-a^2)); x of eye should be ~ g * a
        return [dict(g=b, heading=[amp * v for v in phase(a)])] * T
    raise ValueError(kind)


def read(kind, row, key):
    amp = AMP['amp'] if kind in ('plane', 'glue') else 1.0
    if kind == 'glue':
        return row['eye'][0] / amp
    return row[key] / amp


def errors(kind, art, pairs, K, T, key):
    tls = [timelines(kind, a, b, K, T) for a, b in pairs]
    outs = run(art, tls)
    truth = np.array([a * b for a, b in pairs])
    got = np.array([[read(kind, r, key) for r in o] for o in outs])
    return got, truth


def summary(got, truth, scale=1.):
    err = got / scale - truth[:, None]
    rms = np.sqrt((err ** 2).mean(axis=0))
    below = [t + 1 for t, e in enumerate(rms) if e < 0.05]
    return dict(rms_per_tick=[round(float(e), 4) for e in rms], ticks_to_005=below[0] if below else None,
                best_rms=round(float(rms.min()), 4), best_tick=int(rms.argmin()) + 1)


def instrument(kind, art, pairs, K, T, key, delta=0.02):
    base, n1, n2 = [], [], []
    for a, b in pairs:
        for aa, lst in ((a, base), (a + delta, n1), (a + 2 * delta, n2)):
            lst.append(timelines(kind, min(aa, 1.), b, K, T))
    rows = run(art, base + n1 + n2)
    n = len(pairs)
    arr = [np.array([[read(kind, r, key)] for r in o]) for o in rows]
    return measure_traces(arr[:n], arr[n:2 * n], arr[2 * n:])


def page_data(path):
    cases = [(0.7, -0.5), (0.3, 0.9), (-0.8, 0.25), (0.55, -0.8)]
    out = dict(cases=[], plane=[])
    for K in (4, 8, 16):
        t_art = build(HERE / 'products/time.json', TMP / f't{K}.json', {'inv_k': f'1/{K}'})
        m_art = build(HERE / 'products/mixer.json', TMP / f'm{K}.json', {'inv_k': f'1/{K}', 'keep': f'{K - 1}/{K}'})
        for x, y in cases:
            T = 3 * K
            out['cases'].append(dict(a=x, b=y, K=K, time=[r['ab'] for r in run(t_art, [timelines('time', x, y, K, T)])[0]],
                                     mixer=[r['ab'] for r in run(m_art, [timelines('mixer', x, y, K, T)])[0]]))
    p_art = build(HERE / 'products/plane.json', TMP / 'plane_page.json')
    out['plane'] = [dict(a=x, b=y, ab=run(p_art, [timelines('plane', x, y, 1, 1)])[0][0]['ab']) for x, y in cases]
    Path(path).write_text('// Python reference outputs of the compiled product boards (volumes/products.py --page); '
                          'the page replays them.\nwindow.PRODUCTS_DATA = ' + json.dumps(out) + ';\n')
    print('wrote', path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pairs', type=int, default=200)
    ap.add_argument('--json')
    ap.add_argument('--page', help='write the reference outputs the toy page replays (docs/volume/products_data.js)')
    a = ap.parse_args()
    if a.page:
        return page_data(a.page)
    rng = np.random.default_rng(0)
    pairs = [tuple(p) for p in rng.uniform(-0.95, 0.95, (a.pairs, 2))]
    report = {}
    arts = {}
    for K in (4, 8, 16):
        arts[f'time K={K}'] = ('time', build(HERE / 'products/time.json', TMP / f'time{K}.json', {'inv_k': f'1/{K}'}), K, K + 4)
        arts[f'mixer K={K}'] = ('mixer', build(HERE / 'products/mixer.json', TMP / f'mixer{K}.json',
                                              {'inv_k': f'1/{K}', 'keep': f'{K - 1}/{K}'}), K, 8 * K)
    plane = build(HERE / 'products/plane.json', TMP / 'plane.json')
    glue = build(HERE / 'boards/strip_glue.json', TMP / 'glue.json')
    for amp in (1.0, 0.4):
        arts[f'plane, arrows {amp}'] = ('plane', plane, 1, 8, amp)
        arts[f'glue (learned angle cell), heading {amp}'] = ('glue', glue, 1, 10, amp)
    for name, spec in arts.items():
        kind, art, K, T = spec[:4]
        AMP['amp'] = spec[4] if len(spec) > 4 else 1.0
        keys = ['ab'] if kind == 'glue' else ['ab', 'ab_learned_add']
        report[name] = {}
        for key in keys:
            got, truth = errors(kind, art, pairs, K, T, key)
            s = summary(got, truth)
            if kind == 'glue':   # the learned cell's gain is not 1: fit it on the first half, test on the second
                h = len(pairs) // 2
                t_best = s['best_tick'] - 1
                g = float(np.dot(got[:h, t_best], truth[:h]) / np.dot(truth[:h], truth[:h]))
                s2 = summary(got[h:], truth[h:], scale=g)
                s = dict(raw=s, fitted_gain=round(g, 3), after_gain=s2)
            if key == 'ab':
                s['instrument'] = instrument(kind, art, pairs[:120], K, T, key)
            report[name][key] = s
            short = {k: v for k, v in s.items() if k != 'rms_per_tick'}
            print(f'{name:42} {key:15} {short}')
            print(f'{"":42} rms per tick {s.get("rms_per_tick", s.get("raw", {}).get("rms_per_tick"))[:12]}')
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
