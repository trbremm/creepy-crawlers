"""Second, body-free test and a compact human-readable report."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import numpy as np


def isolated(out):
    data = {}
    with TemporaryDirectory() as temp:
        subprocess.run(['node', 'kraken/clock_isolate.mjs', temp], check=True)
        for f in sorted(Path(temp).glob('*.bin')):
            x = np.fromfile(f, dtype='<f8').reshape(-1, 256)
            p = (abs(np.fft.rfft(x-x.mean(0), axis=0))**2).mean(1)
            p[0] = 0
            k = int(p.argmax())
            # Equal weight to both signs of frequency except the unique Nyquist bin.
            p[1:-1] *= 2
            centered = x-x.mean(0)
            corr = {}
            for ms in (10, 20, 40, 50, 80, 100):
                lag = ms*len(x)//8000
                a, b = centered[lag:], centered[:-lag]
                corr[str(ms)] = float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()))
            data[f.stem] = dict(corr=corr, rate=len(x)//8, hz=k/8,
                                energy={str(h):float(p[h*8]/p.sum()) for h in (10, 25, 30, 50)}, energyHz=int(p.argmax())/8,
                                sd=float(x.std(0).mean()), signed=float(x.mean()),
                                rms=float(np.sqrt((x*x).mean())),
                                share=float(p.max()/p.sum()) if p.sum() else 0)
    (out/'isolate.json').write_text(json.dumps(data, indent=2)+'\n')
    for key, d in data.items():
        print(key, d['hz'], d['energyHz'], round(d['share'], 3), round(d['sd'], 3))


def summarize(out):
    data = json.loads((out/'clock.json').read_bytes())
    quiet = json.loads((out/'quiet.json').read_bytes())
    rows = data['rows']
    assert len(rows) == 66
    for name, ms in dict(original=80, fast=80, short=40, long=160, dense=80,
                         narrow=80, denseSlow=160, cut=None).items():
        times = quiet[name]['first']
        assert times[len(times)//2] == ms
    assert data['audit']['original']['live']['first'][4] == 40
    assert data['audit']['cut']['live']['first'][4] == 30
    assert data['audit']['cut']['clamp']['first'][4] is None
    for r in rows:
        assert r['ticks'] * r['hz'] == 50*r['q']
        assert 0 <= r['writable'] <= 256
        assert all(0 <= n <= 60 for n in r['hits'])

    def middle(record):
        return record['first'][len(record['first'])//2]
    lines = ['# Crossing and rhythm by condition', '',
             'Each row averages three layouts within one arm. Slashes separate individual values in layout order. Blank crossings use a dash. Physics refinement uses the same isolated circuit as baseline.',
             '', 'Condition | Arm | Quiet ms | Hz | Ticks/cycle | Cycles/crossing | Endpoint Hz | Signed | Abs bias | RMS | SD | Writable | Saturated | Torque RMS | Work | Net | Cajal hits',
             '---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---']
    for name in ['original', 'physics1', 'fast', 'short', 'long', 'cut',
                 'dense', 'narrow', 'denseSlow', 'ticks', 'selfTicks']:
        ms = middle(quiet['original' if name == 'physics1' else name])
        for fixed in (False, True):
            group = [r for r in rows if r['name']==name and r['fixed']==fixed]
            assert [r['id'] for r in group] == [0, 1, 2]
            def values(k, factor=1):
                return '/'.join(f'{r[k]*factor:g}' for r in group)
            def mean(k):
                return f'{np.mean([r[k] for r in group]):.4f}'
            line = [name, 'transfer' if fixed else 'fresh', str(ms or '-'),
                    values('hz'), values('ticks'), values('hz', ms/1000) if ms else '-',
                    values('endpointHz'), *map(mean, ['signed', 'absBias', 'rms', 'sd']),
                    values('writable'), values('sat'), *map(mean, ['torqueRms', 'work', 'net']),
                    '/'.join(str(int(x)) for x in np.sum([r['hits'] for r in group], axis=0))]
            lines.append(' | '.join(line))
    lines.extend(['', 'Cajal counts pool 180 test windows per arm in adaptive, frozen and random order. Endpoint Hz uses only the last cortical frame before each motor update. The cycles field in clock.json instead uses detectable crossings under the initial sensory clamp. See the [method](../../../log/2026-12-18/2116-kraken-clock.md).'])
    (out/'README.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    isolated(folder)
    if (folder/'clock.json').exists():
        summarize(folder)
