"""Build the flight packet (unchanged handoff arena, worker-01 pilot and retina) and three fresh sealed world sets."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rhythm_handoff'))
import benchmark
pk = HERE / 'packet'; benchmark.prepare(pk)
w = benchmark.HERE / 'results/20261212/worker-01'
for n in ['pilot', 'sensor', 'cadence']: (pk / f'{n}.cjs').write_bytes((w / f'{n}.cjs').read_bytes())
fresh = []
for s in (40417, 55021, 91283): fresh += benchmark.cases(s)   # never used by the author
(HERE / 'results/fresh_worlds.json').write_text(json.dumps(fresh))
