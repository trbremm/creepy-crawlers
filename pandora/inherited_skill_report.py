"""Report parent and child specificity without fitting a decoder."""
import json
from pathlib import Path
import numpy as np


def calls(rms):
    p, m = np.asarray(rms).transpose(3, 0, 1, 2)
    d = (p-m)/np.maximum(p+m, 1e-20)
    return ((d > .05).sum(2) >= 3).astype(int) - ((d < -.05).sum(2) >= 3), d


def pair(a, i=0, j=1):
    return (a[:, i] == 1) & (a[:, j] == -1)


def indices(mask):
    return np.flatnonzero(mask).tolist()


def report(root):
    for name in ('skill', 'location', 'control'):
        data = json.loads((root/f'inherited-{name}.json').read_text())
        print(name)
        for group, records in data.items():
            if group == 'cards':
                continue
            print(group, 'individuals with blocked buds', np.count_nonzero(records['denied']))
            for age, row in records['ages'].items():
                a, _ = calls(row['rms'])
                if age == '0':
                    assert not a.any()
                    continue
                print(age, 'forward', indices(pair(a)), 'reverse', indices(pair(a,1,0)))
                if group == 'parents':
                    forward, reverse = pair(a), pair(a,1,0)
                else:
                    print('parent match', indices((forward & pair(a)) | (reverse & pair(a,1,0))))
                    print('reverse matches at fixed P/M/N bend', [
                        indices(reverse & pair(a,j,i)) for i,j in [(0,3),(2,1),(5,6)]])
                    print('P calls by label', (a == 1).sum(0).tolist())


if __name__ == '__main__':
    report(Path(__file__).resolve().parents[1]/'pandora/results/growth')
