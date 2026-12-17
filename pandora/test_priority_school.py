"""Regression, paired counterfactual and hive-disconnected learning."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import grow_priority, priority, contrast
from pandora.priority_school import PATHS, assay, trials, walk, train
from pandora.test_branch_field import ROOT, CHILD

PROGRAM = CHILD.split('f = Field.restore')[0].replace('import json, sys, types',
                                                       'import json, sys, types, math') + """
from mendel.branch_field import grow_priority
from volumes.branch_field import PriorityField
if args['state']:
    net = PriorityField.restore(args['state'])
else:
    net = grow_priority(args['card'], args['ports'])
    for p, steps in args['growth']:
        net.field.develop(p, steps)
if args['pulse'] is not None:
    net.consequence(args['pulse'])
net.sense(args['bg'])
events = []
for q, active in args['frames']:
    if q:
        net.field.settle(q, cut=True)
    events.extend(net.tick(map(tuple, active)).values())
print(json.dumps([net.checkpoint(), events, attempts]))
"""


class PrioritySchool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['seed']: r for r in json.loads(PATHS.read_bytes())}

    def test_controls(self):
        for seed, label in [(237, 'first'), (189, 'repeat')]:
            path = ROOT/'pandora/results/valves'/f'priority-{label}.json'
            self.assertEqual(assay(self.rows[seed]), json.loads(path.read_bytes())[0])

    def test_probes_and_card(self):
        row = self.rows[237]
        for i in range(4):
            self.assertEqual(walk(row, i, 128), walk_from_probe(row, i))
        for bad in [dict(decay=1.), dict(retention=True), dict(policy=[0,1])]:
            with self.assertRaises(ValueError):
                grow_priority(dict(priority(), **bad), row['ports'])

    def test_silent_site_has_no_credit(self):
        row = self.rows[214]
        net = grow_priority(priority(), row['ports'])
        train(row, net.field)
        for i,j,bg,old,new,gap,a,b,_ in trials(row, 0):
            if (i,j,bg) != (3,2,0) or old != (1,-1,1,-1) or new != (1,1,-1,-1):
                continue
            net.field.settle(old, cut=True)
            for t, x in enumerate(a[:21]):
                if t == gap:
                    net.field.settle(new, cut=True)
                blocked = x in net.trace.base.pending[0]
                events = net.tick({x,b[t-gap]} if t >= gap else {x})
            if x == (5,7,1) and not blocked and net.trace.previous[x] == old:
                self.assertEqual(net.field.current(x, old), -1)
                self.assertEqual(net.field.current(x, new), 0)
                self.assertNotIn(x, events)
                self.assertNotIn((x,bg), net.tags)
                net.consequence(-1)
                self.assertNotIn((x,bg), net.weights)
                return
            net.tick(())
            net.consequence(0)
        self.fail('Lost the silent probe')

    def test_restart_before_payment(self):
        self.check_restart(priority())

    def test_contrast_restart(self):
        self.check_restart(contrast())

    def check_restart(self, card):
        row = self.rows[237]
        case = next(c for c in trials(row, 0) if c[3][c[0]] != c[4][c[0]])
        i,j,bg,old,new,gap,a,b,_ = case
        frames = []
        for t in range(max(len(a),gap+len(b))+6):
            active = ([a[t]] if t < len(a) else []) + ([b[t-gap]] if gap <= t < gap+len(b) else [])
            frames.append((old if t == 0 else new if t == gap else None, active))
        growth = [(row['ports'][n%4], list(map(int,row['walks'][row['order'][128*(n%4)+n//4]])))
                  for n in range(512)]

        def run(state=None, pulse=None, cue=bg):
            args = dict(state=state, pulse=pulse, bg=cue, frames=frames, card=card,
                        growth=[] if state else growth, ports=row['ports'])
            output = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                             cwd=ROOT, input=json.dumps(args), text=True)
            checkpoint, events, attempts = json.loads(output)
            self.assertFalse(attempts)
            return checkpoint, events

        pending, cold = run()
        self.assertTrue(pending['tags'])
        self.assertFalse(pending['weights'])
        self.assertEqual(cold, [new[i], new[j]])
        self.assertEqual(run(pending, 1)[1], cold)
        learned, reply = run(pending, -1)
        self.assertEqual(reply, [old[i], new[j]])
        self.assertEqual(run(learned, 0)[1], reply)
        self.assertEqual(run(learned, 0, 1-bg)[1], cold)


def walk_from_probe(row, i):
    from pandora.valve_council import first_walks
    return first_walks(row)[i]
