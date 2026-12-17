"""Independent controls and an isolated, fresh-process restart."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from mendel.branch_field import grow, write
from pandora.branch_school import PATHS, QUESTIONS, assay, probes, train
from volumes.branch_field import Field

ROOT = PATHS.parents[1]
# A separate interpreter for every phase. Only the genome, field and standard
# library are available. Feed stimuli through stdin, no access to the evaluator.
CHILD = r"""
import json, sys, types
from pathlib import Path
root = Path.cwd()
allowed = [root/'mendel'/'branch_field.py', root/'volumes'/'branch_field.py']
attempts = []
def audit(event, args):
    if (event.startswith(('socket.', 'subprocess.', 'ctypes.')) or event == 'os.system'
        or (event == 'open' and Path(args[0]) not in allowed)
        or (event == 'import' and args[0].split('.')[0] not in ('mendel', 'volumes'))):
        attempts.append(event)
        raise RuntimeError(event)
sys.addaudithook(audit)
for name, path in zip(('mendel.branch_field', 'volumes.branch_field'), allowed):
    module = types.ModuleType(name)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
from mendel.branch_field import grow
from volumes.branch_field import Field
args = json.load(sys.stdin)
f = Field.restore(args['state']) if args['state'] else grow(args['card'], args['ports'])
for origin, walk in args['train']:
    f.develop(origin, walk)
events = []
for q in args['questions']:
    f.settle(q)
    events.append([[f.excite(tuple(x)) for x in path] for path in args['probes']])
print(json.dumps([f.checkpoint(), events, attempts]))
"""


class BranchField(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(PATHS.read_bytes())
        cls.row = next(r for r in cls.rows if r['seed'] == 240)

    def test_genome_and_checkpoint(self):
        for change in (dict(reach=0), dict(threshold=True), dict(plan=[]), dict(clearance=17)):
            with self.assertRaises(ValueError):
                grow(dict(write(), **change), self.row['ports'])
        f = grow(write(), self.row['ports'])
        f.settle(QUESTIONS['AB'])
        self.assertFalse(any(f.excite(x) for _, path, _ in probes(self.row) for x in path))
        train(self.row, f)
        with self.assertRaises(RuntimeError):
            f.excite((0, 0, 0))
        state = f.checkpoint()
        state['tissue'][0][1][0] = -1
        with self.assertRaises(ValueError):
            Field.restore(state)

    def test_causal_join_and_return(self):
        paths = list(probes(self.row))
        from pandora.branch_school import switches
        self.assertFalse(switches(train(self.row, stop=8), paths))
        self.assertTrue(switches(train(self.row, stop=16), paths))
        f = train(self.row)
        j = (2, 6, -4)
        upstream = [(2, 7, -4), (2, 6, -5)]
        self.assertEqual(f.tissue[j][:4], [0, 0, 128, 127])
        for q, block, expected in [('AB', None, [0, 0]), ('AC', None, [1, -1]),
                                   ('AB', j, [-1, -1]), ('AB', None, [0, 0])]:
            f.settle(QUESTIONS[q], block=block)
            self.assertEqual([f.excite(x) for x in upstream], expected)

    def test_fresh_restart(self):
        for seed in (240, 253, 254, 258):
            r = next(t for t in self.rows if t['seed'] == seed)
            stimuli = [(r['ports'][j%4], list(map(int, r['walks'][r['order'][128*(j%4)+j//4]])))
                       for j in range(512)]

            def run(start, end, state=None):
                data = dict(card=write(), ports=r['ports'], train=stimuli[start:end], state=state,
                            probes=[p for _, p, _ in probes(r)], questions=list(QUESTIONS.values()))
                raw = subprocess.check_output([sys.executable, '-I', '-B', '-S', '-c', CHILD],
                                              cwd=ROOT, input=json.dumps(data).encode())
                checkpoint, events, attempts = json.loads(raw)
                self.assertEqual(attempts, [])
                return checkpoint, events

            whole = run(0, 512)
            checkpoint, _ = run(0, 237)
            self.assertEqual(run(237, 512, checkpoint), whole)
            self.assertEqual(run(512, 512, whole[0]), whole)
            self.assertTrue(any(v for q in whole[1] for walk in q for v in walk))

    def test_measured_cases(self):
        evidence = json.loads((ROOT/'pandora/results/valves/branch-fields.json').read_bytes())
        self.assertEqual([r['seed'] for r in self.rows], list(range(189, 261)))
        for r in self.rows:
            if r['seed'] in (189, 234, 237, 240, 253, 254, 258):
                self.assertEqual(json.loads(json.dumps(assay(r))), evidence[r['seed']-189])
