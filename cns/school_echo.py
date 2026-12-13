"""Train presence readers on a tapped delay line. Export existing meadow gates."""
import json
import sys
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'decide'))
from export_js import strip, CH


def school(seed):
    rng = np.random.default_rng(seed)
    # Balanced sparse and clustered histories, including empty lines.
    x = (rng.random((6000, 64)) < rng.uniform(0, .09, (6000, 1))).astype(float)
    y = np.stack([x[:, :12].max(1), x[:, 12:50].max(1)], axis=1)
    x = np.column_stack((x, np.ones(len(x))))
    w = rng.normal(0, .01, (65, 2))
    m = v = 0
    for t in range(1, 1501):
        i = rng.integers(len(x), size=256)
        grad = x[i].T @ (1/(1+np.exp(-x[i]@w))-y[i])/len(i)
        m = .9*m + .1*grad
        v = .999*v + .001*grad**2
        w -= .08*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
    return w.T.round(8).tolist()


def export():
    parts = {}
    for k, seed in enumerate([31, 53, 79], 1):
        gates = {}
        for job in ('flee', 'rest'):
            cell = CH.Cell(f'gate_{job}_es_v2_s{k}', 1)
            gates[job] = strip(cell.st, cell.outs[0])
        parts[k] = dict(seed=seed, weights=school(seed), **gates)
    return 'globalThis.BoltEcho = '+json.dumps(parts, separators=(',', ':'))+';\n'


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x', encoding='utf8', newline='\n') as out:
        out.write(export())
