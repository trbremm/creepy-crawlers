"""Summarize a tap-ear exam: pair accuracy (quick + spaced), listen accuracy (no false command), per arm, mean and range over seeds."""
import json, sys
import numpy as np

def table(path, points='16', baseline=None):
    r = json.load(open(path)); lv = [str(x) for x in r['levels']]
    def split(v):
        pc = v['per_class']
        return (pc['quick'] + pc['spaced']) / 2, (pc['quiet'] + pc['single'] + pc['step'] + pc['hum']) / 4, v['acc']
    rows = []
    if baseline:
        b = json.load(open(baseline))
        rows.append(('taps.js as is', [[split(b[l])] for l in lv]))
    if 'handwritten_R' in r: rows.append(('taps.js pulses + R', [[split(r['handwritten_R'][l])] for l in lv]))
    for arm in ('hard', 'easy', 'mix', 'hardraw', 'idle', 'tmpl_own', 'tmpl_hard', 'tmpl_clean', 'stack_mix', 'stack_hard'):
        ms = [m for m in r['models'] if m['arm'] == arm]
        if ms: rows.append((arm, [[split(m['scores'][points][l]) for m in ms] for l in lv]))
    out = []
    for name, cells in rows:
        txt = []
        for c in cells:
            a = np.array(c)
            txt.append('pairs %3.0f (%2.0f-%3.0f) listen %3.0f' % (100 * a[:, 0].mean(), 100 * a[:, 0].min(), 100 * a[:, 0].max(), 100 * a[:, 1].mean()))
        out.append(f'{name:18s} | ' + ' | '.join(txt))
    print(f'points {points}; levels ' + ' '.join(lv)); print('\n'.join(out))

if __name__ == '__main__':
    table(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '16', sys.argv[3] if len(sys.argv) > 3 else None)
