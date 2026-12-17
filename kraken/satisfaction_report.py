"""Paired audit of recorded observations, never input to either animal."""
import json
from pathlib import Path
from statistics import mean

folder = Path(__file__).parent / 'results' / 'satisfaction-v1'


def read(name):
    return json.loads((folder / (name + '.json')).read_bytes())


rows = read('results')
old = json.loads((folder.parent / 'reward-v2' / 'results.json').read_bytes())
assert len(rows) == 9
for r, v in zip(rows, old):
    assert r['angle'] == v['angle']
    for k in ('net', 'late', 'work'):
        assert r['base'][k] == v['live'][k]
for subset in (rows, rows[6:]):
    for m in ('base', 'live', 'scaled'):
        print(len(subset), m, {k:round(mean(r[m][k] for r in subset), 6)
              for k in ('bound', 'net', 'late', 'novelty', 'dose')})
for key in ('bound','net','late','novelty'):
    print(key,'increases',sum(r['live'][key] > r['base'][key] for r in rows))
obs, windows = read('observations'), read('windows')
for group, spans in zip(obs, windows, strict=True):
    print(group['hits'],mean(x > .25 for row in spans[40:] for x in row))
    for eye in group['viewers']:
        for row, w in zip(eye['rows'], spans, strict=True):
            for address, value in row:
                assert value == w[address]
pairs = []
for a, b in zip(obs[0]['viewers'], obs[1]['viewers'], strict=True):
    assert a['map'] == b['map']
    for t,(r,s) in enumerate(zip(a['rows'],b['rows'], strict=True)):
        assert r[0][0] == s[0][0]
        if t >= 40:
            pairs.append((r[0][1],s[0][1]))
print(len(pairs),'mean absolute range change',mean(abs(x-y) for x,y in pairs),
      'crossings',sum((x>.25)!=(y>.25) for x,y in pairs),
      'above .01',sum(abs(x-y)>.01 for x,y in pairs))
