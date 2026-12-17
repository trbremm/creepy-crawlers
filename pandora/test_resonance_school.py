"""Disjoint observations, polarity, and restricted-process replay."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import grow_resonance, resonance
from volumes.branch_field import ResonanceField
from .resonance_school import DEST, PATHS, assay, fixture, give
from .test_branch_field import ROOT, CHILD

PROGRAM = CHILD.split('f = Field.restore')[0] + """
from volumes.branch_field import ResonanceField
net = ResonanceField.restore(args['state'])
events = []
for site,q,pulse in args['replay']:
    events.append(net.respond(tuple(site),q))
    net.consequence(pulse)
print(json.dumps([net.checkpoint(), events, attempts]))
"""


class Profiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['seed']:r for r in json.loads(PATHS.read_bytes())}

    def test_examples(self):
        for saved in json.loads(DEST.read_bytes())[:6]:
            replay = assay(self.rows[saved['seed']])
            self.assertEqual(json.loads(json.dumps(replay)),saved)

    def test_index_and_restart(self):
        net,(a,b,c,d),left,right,foil = fixture(self.rows[189])
        initial = net.checkpoint()
        trials = []
        events = []
        for p,start,labels in [(a,0,left),(c,8,[-s for s in right]),
                               (d,8,[-s for s in foil]),(b,0,left+right)]:
            for i,s in enumerate(labels,start):
                event = net.respond(p,i)
                events.append(event)
                pulse = event[0]*s
                net.consequence(pulse)
                trials.append([p,i,pulse])
        self.assertFalse(net.infer(16).get(c,0))
        for p,s in [(a,1),(c,0),(d,0)]:
            event = net.respond(p,16)
            events.append(event)
            pulse = event[0]*s
            net.consequence(pulse)
            trials.append([p,16,pulse])
        self.assertLess(events[-2][1],0)
        self.assertEqual(events[-1][1],0)
        self.assertNotIn((c,16),net.memory)
        # A direct exception takes priority over an inferred association.
        give(net,c,16,1)
        self.assertGreater(net.infer(16)[c],0)
        def run(state,stimuli):
            raw = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                         cwd=ROOT, text=True,
                                         input=json.dumps(dict(state=state,replay=stimuli)))
            after,seen,attempts = json.loads(raw)
            self.assertFalse(attempts)
            return after,seen
        halfway,x = run(initial,trials[:40])
        after,y = run(halfway,trials[40:])
        self.assertEqual(x+y,json.loads(json.dumps(events)))
        self.assertEqual(run(initial,trials)[0],after)

    def test_validation(self):
        row = self.rows[189]
        for extra in (dict(rounds=9),dict(rounds=False),dict(partner=[])):
            with self.assertRaises(ValueError):
                grow_resonance(dict(resonance(),**extra),row['ports'])
        net,sites,*_ = fixture(row)
        give(net,sites[0],1,1)
        state = net.checkpoint()
        state['memory'][0][1] = -1
        with self.assertRaises(ValueError):
            ResonanceField.restore(state)
