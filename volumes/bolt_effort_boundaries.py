"""Compare exact BOLT evidence and the frozen field on fresh/duplicate sequences."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
import torch
from bolt_effort_replay import load_archive, fp, simulate, first, ROOT
from engine import Runner


def build(program, pattern, sign):
    slots = {name: pair[0] for name, pair in program['inputs'].items()}
    runner = Runner.from_program(program)
    fresh, high, trace = [], [], []
    for symbol in pattern:
        value = sign*100 if symbol == 'H' else 0
        for is_fresh in (True, False):
            inputs = dict(encoder_x=value, encoder_y=0, inertial_x=0, inertial_y=0,
                          fresh=is_fresh, reset=is_fresh and symbol == 'R')
            trace.append(runner.step([(slots[k], v) for k, v in inputs.items()]))
            fresh.append(is_fresh); high.append(.5 if symbol == 'H' else 0.)
    return high, fresh, trace


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--revision', default='origin/main')
    ap.add_argument('--out', type=Path, required=True); args = ap.parse_args()
    revision = subprocess.run(['git', 'rev-parse', args.revision], cwd=ROOT, check=True,
                              capture_output=True, text=True).stdout.strip()
    archive = load_archive(revision)
    program = archive['full']['runs'][0]['program']
    patterns = {'brief': 'LLL'+'HHH'+'L'*50, 'separated': 'LLL'+'HH'+'L'+'HH'+'L'*50,
                'reset': 'LLL'+'HHHHHH'+'R'+'L'*50}
    cases = []
    for name, pattern in patterns.items():
        for sign in (-1, 1):
            high, fresh, trace = build(program, pattern, sign)
            cases.append(dict(name=name, sign=sign, high=high, fresh=fresh, exact=trace))
    # The exact port uses squared distance, so mirroring must preserve all outputs.
    for i in range(0, len(cases), 2): assert cases[i]['exact'] == cases[i+1]['exact']
    T = max(len(c['high']) for c in cases)
    for c in cases:
        c['high'] += [0.]*(T-len(c['high'])); c['fresh'] += [False]*(T-len(c['fresh']))
    u = torch.tensor([c['high'] for c in cases]); fresh = torch.tensor([c['fresh'] for c in cases])
    rows = []
    for seed in (1, 2, 3):
        part = fp.load(f'effort_lp94_s{seed}')
        for density in (.5, 1., 2., 3.):
            for placement in (11, 29, 47):
                out, _ = simulate(part, u, fresh, density, placement)
                for i, c in enumerate(cases):
                    exact = c['exact']; threshold = out[i] >= .08
                    start = first(threshold)
                    fall = (start + first(~threshold[start:]) if start is not None and first(~threshold[start:]) is not None else None)
                    rows.append(dict(seed=seed, density=density, placement=placement, name=c['name'], sign=c['sign'],
                                     field_first=start, field_fall=fall, exact_first=first([r[2] for r in exact]),
                                     exact_reset_held=exact[18][2] if c['name']=='reset' else None,
                                     field_at_reset=float(out[i, 18]) if c['name']=='reset' else None,
                                     output=out[i].tolist(), exact=exact))
    result = dict(revision=revision, cases=cases, rows=rows, threshold=.08,
                  note='Synthetic fixed-input control; reset exists in exact reference but not learned field port.')
    with args.out.open('x', encoding='utf-8') as f: json.dump(result, f, separators=(',', ':'), allow_nan=False)
    for name in patterns:
        r = [x for x in rows if x['name']==name and x['density']==1. and x['sign']==1]
        print(name, 'field crossings', sum(x['field_first'] is not None for x in r), '/', len(r),
              'exact crossings', sum(x['exact_first'] is not None for x in r),
              'field reset range', (min(x['field_at_reset'] for x in r), max(x['field_at_reset'] for x in r)) if name=='reset' else None)


if __name__ == '__main__': main()
