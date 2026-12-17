"""Read saved turnover trials, counting founders separately from snapshots."""
import json
from pathlib import Path
import numpy as np


def report(path):
    trials = json.loads(path.read_text())['runs']
    for live in (False, True):
        group = [r for r in trials if r['reversible'] == live]
        if not group:
            continue
        def values(key):
            return np.array([[f[key] for f in r['timeline']] for r in group]).reshape(
                len(group), 24, 4, 3).transpose(0, 2, 1, 3).reshape(-1, 24, 3)
        count = values('active')
        print(path.stem, 'live' if live else 'original')
        print('336,672,1008 by gap, steady, switch', count[:,7::8].sum(0).tolist())
        print('gap shrank then grew', int(((count[:,7,0] > count[:,15,0]) &
              (count[:,23,0] > count[:,15,0])).sum()))
        for key in ('retired', 'denied'):
            print(key, values(key)[:,-1].sum(0).tolist())
        for age in ['336','672','1008']:
            pulls = np.array([r['samples'][age]['rms'] for r in group]).reshape(-1,3,4,2)
            contrast = (pulls[...,0]-pulls[...,1])/np.maximum(pulls.sum(-1),1e-20)
            print(age, 'mean A-B contrast', contrast.mean((0,2)).round(4).tolist(),
                  'A or B calls', ((contrast>.05).sum(2)>=3).sum(0).tolist(),
                  ((contrast<-.05).sum(2)>=3).sum(0).tolist())


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]/'pandora/results/growth'
    for name in ('clean','gated','protected','higher','weak','delay'):
        report(root/f'turnover-{name}.json')
