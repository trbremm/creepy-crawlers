"""Check the material physically, the intervention, and the isolated restart."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import circulation, grow_circulation
from pandora.circulation_school import assay, scan, start, observe, routes
from pandora.test_branch_field import ROOT, CHILD
from volumes.branch_field import Circulation

PROGRAM = CHILD.split('f = Field.restore')[0] + """
from volumes.branch_field import Circulation
from mendel.branch_field import grow_circulation
net = (Circulation.restore(args['state']) if args['state'] else
       grow_circulation(args['card'], [(tuple(p),v) for p,v in args['phases']]))
for _ in range(args['ticks']):
    net.tick()
print(json.dumps([net.checkpoint(), attempts]))
"""


class Circuits(unittest.TestCase):
    def test_isolated(self):
        phases = list(start(1).phase.items())
        def run(ticks, state=None):
            data = dict(card=circulation(), phases=phases, ticks=ticks, state=state)
            raw = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                          cwd=ROOT, input=json.dumps(data), text=True)
            after, attempts = json.loads(raw)
            self.assertFalse(attempts)
            return after
        full = run(32)
        self.assertTrue(full['mobile'])
        self.assertEqual(full,run(25,run(7)))
        self.assertEqual(full,json.loads(json.dumps(self.after(1,32).checkpoint())))

    def after(self,seed,n):
        net = start(seed)
        for _ in range(n):
            net.tick()
        return net

    def test_tracer(self):
        net = self.after(1,5)
        cycles, decisive, doses, _, _ = observe(Circulation.restore(net.checkpoint()),detail=True)
        origin = (1,0,3)
        self.assertIn(origin,decisive)
        cycle, = [c for c,m,_ in cycles if c[0] == origin]
        net.flow.release(origin,1)
        # Separate dye follows the exact same moving field. Discard dye taking
        # any other exit to isolate this material from even a single backtrack.
        for point in cycle[1:] + (origin,):
            bound = net.tick()
            for p,s in list(net.flow.mobile):
                if s == 1 and p != point:
                    del net.flow.mobile[p,s]
        self.assertAlmostEqual(bound[origin,1],doses[origin],places=14)
        self.assertEqual(net.phase[origin],0)

    def test_timing_and_controls(self):
        base = ROOT/'log/2026-12-17'
        for name,run in [('circulation',assay),('circulation-hits',scan)]:
            rows = json.loads((base/(name+'.json')).read_bytes())
            for seed in (1,8,9):
                self.assertEqual(json.loads(json.dumps(run(seed))),rows[seed])
        self.assertFalse(any(routes(start(0)).values()))
        with self.assertRaises(ValueError):
            grow_circulation(dict(circulation(), path=[]),start(0).phase)

    def test_uniform_start(self):
        net = grow_circulation(circulation(), {p:3 for p in start(0).phase})
        for _ in range(32):
            net.tick()
        self.assertFalse(any(routes(net).values()))
        self.assertFalse(any(net.phase.values()))
