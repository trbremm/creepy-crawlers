"""Tables for the depth checks: python summarize.py -> summary.json and printed tables"""
import json, glob
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
rows = []
for f in sorted(glob.glob(str(HERE / 'rs_*.json'))): rows += json.load(open(f))
out = {}
fam = lambda p: 'cord relay' if p.startswith('relay') else 'field relay'
print('family n period arm | m: pass/total mean leak mean error (quarter vs separate error)')
for fm in ['cord relay', 'field relay']:
    for n in [4, 12]:
        for P in [8, 16, 32]:
            for arm in ['same', 'quarter', 'unknown', 'separate']:
                line = []
                for m in [.5, 1, 2, 3]:
                    r = [x for x in rows if fam(x['part']) == fm and x['n'] == n and x['period'] == P and x['arm'] == arm and x['m'] == m]
                    if not r: continue
                    cell = dict(passed=sum(x['passed'] for x in r), total=len(r), leak=float(np.mean([x['leak'] for x in r])),
                                error=float(np.mean([x['error'] for x in r])), choice=float(np.mean([x['choice'] for x in r])),
                                parts_pass={p: sum(x['passed'] for x in r if x['part'] == p) for p in sorted({x['part'] for x in r})})
                    out[f'{fm}|{n}|{P}|{arm}|{m}'] = cell
                    line.append(f"{m}x {cell['passed']}/{cell['total']} L{cell['leak']:.3f} E{cell['error']:.3f} C{cell['choice']:.2f}")
                print(fm, n, P, arm, ' | '.join(line))
# per part, quarter, period 16/32, 1-3x: does sharing cost more than the path itself?
print('\nper part: quarter error minus separate error, mean over m in 1-3x, draws')
for p in sorted({x['part'] for x in rows}):
    for n in [4, 12]:
        s = []
        for P in [8, 16, 32]:
            q = np.mean([x['error'] for x in rows if x['part'] == p and x['n'] == n and x['period'] == P and x['arm'] == 'quarter' and x['m'] >= 1])
            e = np.mean([x['error'] for x in rows if x['part'] == p and x['n'] == n and x['period'] == P and x['arm'] == 'separate' and x['m'] >= 1])
            s.append(f'P{P} q{q:.3f} sep{e:.3f}')
        print(p, n, ' '.join(s))
Path(HERE / 'summary.json').write_text(json.dumps(out, indent=1))
