"""Audit parent replay, summarize behaviour and held timing decisions."""
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).parent / 'results'
folder = root / 'curiosity-v1'


def read(name):
    return json.loads((folder / (name+'.json')).read_bytes())


rows = read('results')
parent = json.loads((root / 'satisfaction-v1/results.json').read_bytes())
for r, p in zip(rows, parent, strict=True):
    assert r['angle'] == p['angle']
    for k in ('net','late','work','novelty'):
        assert r['base'][k] == p['live'][k]
for m in ('base','live','matched'):
    print(m, {k:mean(v[m][k] for v in rows) for k in ('novelty','net','late','work')})
for k in ('net','late','novelty'):
    print(k,'increases',sum(v['live'][k] > v['base'][k] for v in rows))
pairs = read('pairs')
assert pairs[:6] == read('short')[:6]
for shift in (12,6):
    windows = [tape[250:274] for pair in pairs[:6] for tape in pair]
    print(shift,mean(abs(w[i][1]-w[(i+shift)%24][1]) for w in windows for i in range(24)))
for name in ('cajal','cajal-short','cajal-cross'):
    trials = read(name)
    for t in trials:
        assert t['lessons'] == t['blind'] == 576
    print(name, {k:sum(t[k]['correct'] for t in trials) for k in
                 ('paired','left','right','shuffled','frozen','reverse')})
    print('per reader', [t['paired']['correct'] for t in trials])
