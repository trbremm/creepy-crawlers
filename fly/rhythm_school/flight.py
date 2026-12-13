"""Run unchanged handoff arena on matched worlds. Results are saved outside the packets."""
import json
from pathlib import Path
import subprocess
import sys
import os
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'rhythm_handoff'))
import benchmark

worker = benchmark.HERE / 'results/20261212/worker-01'
reader = (ROOT / 'docs/volume/rhythm.js').read_text()


seam = os.environ.get('RHYTHM_MODE') == 'seam'
feedback = seam or os.environ.get('RHYTHM_MODE') == '1'
prefix = 'seam_' if seam else 'mode_' if feedback else ''
seeds = range(1,4) if feedback else range(4)


def cadence(seed):
    if not seed:
        return (worker / 'cadence.cjs').read_text()
    weights = (HERE / f'rhythm_s{seed}.json').read_text()
    code = reader + '\nmodule.exports = () => { const tick = rhythmReader(' + weights + '); return x => tick(x).alternating; };'
    if feedback:
        code = reader + '\nmodule.exports = () => { const tick = rhythmReader(' + weights + """);
          let mode = 0;
          return x => {
            const out = tick(x);
            if (x.pulse) mode = -.75*mode + .25*(out.short-out.long);
            return Math.abs(mode) >= .8 ? out.alternating : 0;
          };
        };"""
    if seam:
        code = (reader + '\n' + (ROOT/'docs/volume/seam.js').read_text() +
                '\nmodule.exports = () => { const tick = rhythmReader(' + weights + """);
          const cross = makeSeam();
          let level = 0;
          return x => {
            const out = tick(x);
            if (x.pulse) level = cross(out.short-out.long);
            return Math.abs(level) >= .8 ? out.alternating : 0;
          };
        };""")
    return code


if __name__ == '__main__':
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        packet = Path(tmp) / 'packet'
        benchmark.prepare(packet)
        for name in ['pilot', 'sensor']:
            (packet / f'{name}.cjs').write_bytes((worker / f'{name}.cjs').read_bytes())
        for seed in seeds:
            code = cadence(seed)
            (packet / 'cadence.cjs').write_text(code)
            out = Path(tmp) / f'{seed}.json'
            subprocess.run(['node', packet/'arena.cjs', packet, HERE/'worlds.json', out], check=True)
            result = json.loads(out.read_text())
            results[seed] = {k:v for k,v in result.items() if k != 'live'}
            results[seed]['visual'] = result['live']['visual']
    (HERE/(prefix+'flight.json')).write_text(json.dumps(results, indent=1))
