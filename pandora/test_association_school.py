"""Association controls and replay without the hive or evaluator."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import association, grow_association
from volumes.branch_field import AssociationField
from .association_school import ALL, HIDDEN, DEST, PATHS, assay, train
from .association_pairs import assay as paired
from .test_branch_field import ROOT, CHILD

PROGRAM = CHILD.split('f = Field.restore')[0] + """
from volumes.branch_field import AssociationField
net = AssociationField.restore(args['state'])
events = []
for x,pulse in args['replay']:
    events.append(net.respond(x))
    net.consequence(pulse)
print(json.dumps([net.checkpoint(),events,attempts]))
"""


class Association(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['seed']:r for r in json.loads(PATHS.read_bytes())}

    def test_examples(self):
        for seed in (189,191,195,214):
            saved = next(r for r in json.loads(DEST.read_bytes()) if r['seed']==seed)
            self.assertEqual(assay(self.rows[seed]),saved)
        for balanced in (False,True):
            name = 'association-balanced.json' if balanced else 'association-pairs.json'
            for saved in json.loads(DEST.with_name(name).read_bytes())[:2]:
                result = paired(self.rows[saved['seed']],balanced)
                self.assertEqual(json.loads(json.dumps(result)),saved)

    def test_replay(self):
        row = self.rows[195]
        net = grow_association(association(),row['ports'])
        train(row,net.field)
        net.mature()
        initial = net.checkpoint()
        trials = []
        expected = []
        for phase in range(2):
            examples = [x for x in ALL if x not in HIDDEN]*12
            for k,x in enumerate(examples + ALL):
                event = net.respond(x)
                expected.append(event)
                target = x[0] if phase == 0 else x[0]*x[1]
                pulse = event[0]*target if k < len(examples) else 0
                net.consequence(pulse)
                trials.append((x,pulse))

        def run(state,stimuli):
            raw = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                         cwd=ROOT, text=True,
                                         input=json.dumps(dict(state=state,replay=stimuli)))
            after,events,attempts = json.loads(raw)
            self.assertFalse(attempts)
            return after,events
        midway,first = run(initial,trials[:160])
        final,later = run(midway,trials[160:])
        self.assertEqual([final,first+later],json.loads(json.dumps([net.checkpoint(),expected])))
        self.assertEqual([e[0] for e in first[-16:]], [x[0] for x in ALL])
        self.assertGreater(sum(e[0]==x[0]*x[1] for e,x in zip(later[-16:],ALL)),8)

    def test_address_validation(self):
        row = self.rows[195]
        for extra in (dict(prior=0.),dict(retention=True),dict(correct=0)):
            with self.assertRaises(ValueError):
                grow_association(dict(association(),**extra),row['ports'])
        net = grow_association(association(),row['ports'])
        train(row,net.field)
        net.mature()
        net.respond(ALL[0])
        with self.assertRaises(RuntimeError):
            net.checkpoint()
        net.consequence(1)
        state = net.checkpoint()
        state['memory'][0][1] = []
        with self.assertRaises(ValueError):
            AssociationField.restore(state)
