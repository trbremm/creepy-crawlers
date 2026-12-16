"""Run from the root with python -m volumes.hive_ca.check [--train]."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from ca.ca import ca_step, boards

HERE = Path(__file__).parent
FREEZE = HERE / 'brains.json'


def index(b):
    return 9*b + sum(np.roll(b, (i,j), (1,2))
                     for i in (-1,0,1) for j in (-1,0,1) if i or j)


def lesson(rule, seed):
    b, next_b = boards(np.random.default_rng(seed), 100, 16, rule)
    x = index(b)
    y = [np.unique(next_b[x == i]).item() for i in range(18)]
    return dict(seed=seed, rule=rule, y=y)


def bridge(data):
    return json.loads(subprocess.check_output(
        ['node', str(HERE / 'bridge.cjs')], input=json.dumps(data), text=True))


def check(rule, seed, result):
    patches = ((np.arange(512)[:,None] >> np.arange(9)) & 1).astype('uint8').reshape(-1,3,3)
    target = ca_step(patches, rule)[:,1,1]
    ids = index(patches)[:,1,1]
    errors = {k:int(np.sum(np.array(result[k])[ids] != target))
              for k in ('bits','cut','cross','first','raw')}
    bits = np.array(result['bits'], dtype='uint8')
    assert set(bits) <= {0,1}
    rng = np.random.default_rng(999)
    truth = (rng.random((64,16,16)) < .35).astype('uint8')
    b = truth.copy()
    ok = np.ones(64, dtype=bool)
    for _ in range(200):
        b = bits[index(b)]
        truth = ca_step(truth, rule)
        ok &= (b == truth).all((1,2))
    print(rule, seed, 'distinct', result['distinct'], 'links', result['links'], 'errors/512', errors,
          'six (dead,live)', bits[[6,15]].tolist(), 'perfect/64', int(ok.sum()))


if __name__ == '__main__':
    if '--train' in sys.argv:
        rows = [lesson(rule,seed) for rule in ('highlife','life') for seed in (11,29,47)]
        data = [dict(rule=r['rule'],seed=r['seed'],brain=o['brain'],first=o['first'],raw=o['raw'])
                for r,o in zip(rows,bridge(rows))]
        FREEZE.write_text(json.dumps(data, indent=2)+'\n')
    data = json.loads(FREEZE.read_text())
    for r,o in zip(data,bridge(data)):
        check(r['rule'],r['seed'],{**r,**o})

