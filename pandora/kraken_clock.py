"""Offline multirate assay. Run python -m pandora.kraken_clock OUT."""
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from .cajal_swim import observers, ROOT

sys.path.insert(0, str(ROOT/'kraken'))
from rhythm_report import probe


def measure(path, audit):
    d = json.loads(path.read_bytes())
    rest = np.array(d.pop('rest'))
    x = np.fromfile(path.with_suffix('.bin'), dtype='<f8').reshape(-1, 256)
    q = d['q']
    assert len(x) == q*400 and np.isfinite(x).all()
    def spectrum(y):
        p = (abs(np.fft.rfft(y-y.mean(0), axis=0))**2).mean(1)
        return p/p.sum()
    p = spectrum(x)
    k = 1+p[1:].argmax()
    first = audit.get(d['name'], audit['original'])['clamp']['first']
    ms = first[len(first)//2]
    return dict(**d, hz=float(k/8), share=float(p[k]), ticks=float(400*q/k),
                cycles=None if ms is None else float(ms*k/8000),
                endpointHz=float((1+spectrum(x[q-1::q])[1:].argmax())/8),
                power25=float(p[200]), powerNyquist=float(p[-1]),
                signed=float(x.mean()), absBias=float(abs(x.mean(0)).mean()),
                rms=float(np.sqrt((x*x).mean())), sd=float(x.std(0).mean()),
                flips=float(np.mean(x[1:]*x[:-1]<0)),
                writable=probe(rest), sat=int(sum(abs(rest)>=.34999)))


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    cmd = ['node', 'kraken/clock.mjs']
    audit = json.loads(subprocess.check_output([*cmd, '.', 'audit'], cwd=ROOT))
    quiet = json.loads(subprocess.check_output([*cmd, ".", "quiet"], cwd=ROOT))
    (out/"quiet.json").write_text(json.dumps(quiet, indent=2)+"\n")
    groups = json.dumps(observers([11])[0]).encode()
    names = ['original', 'fast', 'ticks', 'short', 'long', 'selfTicks',
             'cut', 'dense', 'narrow', 'denseSlow', 'physics1']
    with TemporaryDirectory() as temp:
        def swim(i):
            subprocess.run([*cmd, temp, str(i), *names], cwd=ROOT, input=groups, check=True)
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(swim, range(3)))
        rows = [measure(path, audit) for path in sorted(Path(temp).glob('*.json'))]
        assert len(rows) == len(names)*6
        (out/'clock.json').write_text(json.dumps(dict(audit=audit, rows=rows), indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
