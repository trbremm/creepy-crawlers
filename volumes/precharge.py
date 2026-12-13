"""A pre-charged plane multiplier (owner 12-13 18:37: "Can't we pre trigger the multiplier with a capacitor?").

Board volumes/products/precharged.json: b -> shelf number-to-angle cell -> store -> twist the a arrow both ways ->
shelf adder -> halve. Read-outs: live (no store), held (exact sample-and-hold: switch on load), learned_hold (shelf
hold part hold_d97_field_s1). The a arrow has length AMP = 0.4 (the adder's schooled range, L03); outputs / AMP.

Tests over random pairs (a, b), each a step at tick STEP:
  a_step   b steady from tick 0; a jumps from a0 to a1 at STEP           (does a pre-charged angle make a fast?)
  b_step   a steady; b jumps from b0 to b1 at STEP                        (what a change of b costs)
  cold     a and b both appear at STEP from silence                       (the reference: PR 348's ~5 ticks)
  unplug   b loaded for 8 ticks (load = 1), then b's input is 0 and load = 0; a jumps at STEP; true product uses
           the loaded b                                                   (does the store hold b, and how long)
Run: python volumes/precharge.py [--pairs 200] [--json volumes/results/precharge.json]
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
AMP, STEP, T = 0.4, 12, 40
OUTS = ('live', 'held', 'learned_hold')


def phase(x):
    al = math.acos(max(-1., min(1., x)))
    return [AMP * math.cos(al), AMP * math.sin(al)]


def silence():
    return dict(a=[0., 0.], b=0., load=0)


def timeline(test, a0, a1, b0, b1):
    rows, truth = [], []
    for t in range(T):
        if test == 'a_step':
            a, b, load, tb = (a0 if t < STEP else a1), b0, 1, b0
        elif test == 'b_step':
            a, b, load, tb = a0, (b0 if t < STEP else b1), 1, (b0 if t < STEP else b1)
        elif test == 'cold':
            if t < STEP:
                rows.append(silence()); truth.append(0.); continue
            a, b, load, tb = a1, b1, 1, b1
        elif test == 'unplug':
            a = a0 if t < STEP else a1
            load = 1 if t < 8 else 0
            b, tb = (b0 if t < 8 else 0.), b0
        else:
            raise ValueError(test)
        rows.append(dict(a=phase(a), b=b, load=load))
        truth.append((a0 if (test in ('a_step', 'unplug') and t < STEP) or test == 'b_step' else a1) * tb)
    return rows, truth


def run(art, timelines):
    text = '\n'.join(json.dumps(r) for tl in timelines for r in tl + [None]) + '\n'
    r = subprocess.run([sys.executable, '-m', 'volumes', 'run', art], input=text, capture_output=True, text=True,
                       check=True)
    rows = [json.loads(s) for s in r.stdout.splitlines() if s.strip()]
    return [rows[i * T:(i + 1) * T] for i in range(len(timelines))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pairs', type=int, default=200)
    ap.add_argument('--json')
    a = ap.parse_args()
    rng = np.random.default_rng(0)
    quads = rng.uniform(-0.95, 0.95, (a.pairs, 4))
    art = str(Path(tempfile.mkdtemp()) / 'precharged.json')
    subprocess.run([sys.executable, '-m', 'volumes', 'build', str(HERE / 'products/precharged.json'), '--out', art],
                   check=True, capture_output=True)
    report = {}
    for test in ('a_step', 'b_step', 'cold', 'unplug'):
        tls, truths = zip(*[timeline(test, *q) for q in quads])
        outs = run(art, list(tls))
        truth = np.array(truths)
        report[test] = {}
        for o in OUTS:
            got = np.array([[r[o] / AMP for r in tr] for tr in outs])
            rms = np.sqrt(((got - truth) ** 2).mean(axis=0))
            after = rms[STEP:]
            ok = [i for i in range(len(after)) if after[i:].max() < 0.05]
            report[test][o] = dict(ticks_after_step=ok[0] if ok else None, rms_before=round(float(rms[STEP - 1]), 4),
                                   rms_at=[round(float(x), 4) for x in after[:12]],
                                   rms_end=round(float(rms[-1]), 4))
            r = report[test][o]
            print(f'{test:7} {o:13} ticks to stay < 0.05: {r["ticks_after_step"]}  before {r["rms_before"]}  '
                  f'end {r["rms_end"]}  after step {r["rms_at"][:8]}')
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
