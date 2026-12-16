"""Audit paired replays and export the first untouched omission world."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
def load(name, start):
    data = json.loads((root / f'disposition-{name}.json').read_text())
    assert [(d['world'], d['seed']) for d in data] == [
        (w, s) for w in range(start, start+12) for s in (1, 2, 3)]
    for d in data:
        assert [len(h['errors']) for h in d['histories']] == [0, 2, 12]
        assert d['places'][1] == -1
        for r in d['rows']:
            q, p, u = r['scores']
            assert r['swaps'] == [u, q]
            if r['arm'] in ('baseline', 'mirror', 'cut', 'slowCut', 'straight'):
                assert q == p == u and len(set(r['onset'])) == 1
            if r['arm'] == 'slow':
                assert q[2:] == p[2:] == u[2:]
                assert r['onset'][1] == r['onset'][2]
                if r['gap'] >= 200:
                    assert q == p == u and len(set(r['onset'])) == 1
    return data

fresh = load('fresh', 811)
tail = load('tail', 921)
assert sum(d['places'][0] == 35 for d in fresh) == 33
for d in tail:
    arms = {r['arm']: r for r in d['rows'] if r['gap'] == 100}
    full, last, earlier = (arms[k] for k in ('slow','slowLast','slowEarlier'))
    for i in (1, 2):
        assert abs(full['onset'][i]-last['onset'][i]) <= 2
        assert abs(full['scores'][i][0]-last['scores'][i][0]) <= 2
    if d['seed'] == 2:
        assert [s[0] for s in last['scores']] == [38,29,29]
        assert [s[0] for s in earlier['scores']] == [38,38,41]
        assert full['onset'] == [46,44,44]
asset = root.parent / 'docs/bolt/disposition-data.js'
payload = 'window.omissionReplay = ' + json.dumps(tail[:3], separators=(',', ':')) + ';\n'
if '--export' in sys.argv:
    asset.write_text(payload, encoding='utf8')
assert asset.read_text(encoding='utf8') == payload
print('36 transfer pairs and 36 omission pairs checked. World 921 matches the page.')
