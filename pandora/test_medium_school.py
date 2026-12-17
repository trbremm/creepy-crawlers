"""Single-release interventions with the same physical pair and consequence."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import grow_priority, medium, priority
from volumes.branch_field import PriorityField
from pandora.priority_school import PATHS, present, train, trials
from pandora.test_priority_school import PROGRAM, ROOT


class Medium(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row = next(r for r in json.loads(PATHS.read_bytes()) if r['seed'] == 214)
        cls.case = trials(cls.row, 0)[1]

    def grow(self, card):
        net = grow_priority(card, self.row['ports'])
        train(self.row, net.field)
        return net

    def test_isolate_deposits(self):
        for card in (priority(), medium()):
            net = self.grow(card)
            self.assertEqual(present(net, self.case)[1], [[], [-1]])
            deposits = net.tags.copy()
            self.assertEqual(len(deposits), 13 if 'medium' in card else 0)
            for key, tag in deposits.items():
                net.weights.clear()
                net.tags = {key:tag}
                net.consequence(-1)
                self.assertEqual(present(net, self.case)[1], [[-1],[-1]])
            net.weights.clear()
            net.tags = deposits.copy()
            net.consequence(-1)
            expected = [[-1],[-1]] if deposits else [[],[-1]]
            self.assertEqual(present(net, self.case)[1], expected)
            if deposits:
                relay = net.trace.base
                permits = relay.permits
                relay.permits = lambda p,k,t: (p,0) not in deposits and permits(p,k,t)
                self.assertEqual(list(map(len,present(net,self.case)[1])), [13,1])

    def test_direction(self):
        with self.assertRaises(ValueError):
            self.grow(medium('oracle'))
        for route,target in [('valve',(4,7,1)), ('flip',(5,6,1))]:
            net = self.grow(medium(route))
            net.deposit((5,7,1),1)
            self.assertEqual(net.tags, {((5,7,1),0):[0.,.5], (target,0):[0.,.5]})
            copy = PriorityField.restore(net.checkpoint())
            copy.deposit((5,7,1),1)
            self.assertEqual(copy.tags[target,0][1], 1.)

    def test_only_neighbours_can_learn(self):
        # Restrict release to one site and prevent its own uptake.
        source = (5,7,1)
        for route, expected in [('local',[]), ('valve',[-1]), ('flip',[]), ('all',[-1])]:
            net = self.grow(medium(route))
            deposit = net.deposit
            net.deposit = lambda p,i: deposit(p,i) if p == source else None
            present(net,self.case)
            del net.tags[source,0]
            net.consequence(-1)
            self.assertEqual(present(net,self.case)[1], [expected,[-1]])

    def test_two_backgrounds(self):
        from pandora.medium_school import assay
        folder = PATHS.parent / 'results/valves'
        rows = json.loads((folder / 'paired-choice.json').read_bytes())
        baseline = json.loads((folder / 'medium.json').read_bytes())
        self.assertEqual(len(rows), 17)
        for row, original in zip(rows, baseline, strict=True):
            self.assertEqual(row['seed'], original['seed'])
            for mode in ('local', 'shuffle', 'spike'):
                counts = row['arms'][mode].copy()
                both = counts.pop('both')
                self.assertLessEqual(2 * both, counts['conflict'])
                self.assertGreaterEqual(both, counts['conflict'] - 48)
                self.assertEqual(counts, original['arms'][mode])
        saved = next(r for r in rows if r['seed'] == 214)
        self.assertEqual(assay(self.row, paired=True), saved)
        self.assertEqual(saved['arms']['local']['right'], 73)
        self.assertEqual(saved['arms']['local']['both'], 0)

    def test_disconnected(self):
        _,_,bg,old,new,gap,a,b,_ = self.case
        frames = []
        for t in range(max(len(a),gap+len(b))+6):
            active = ([a[t]] if t < len(a) else []) + ([b[t-gap]] if gap <= t < gap+len(b) else [])
            frames.append((old if t == 0 else new if t == gap else None, active))

        def run(state, pulse):
            args = dict(state=state, pulse=pulse, bg=bg, frames=frames)
            output = subprocess.check_output([sys.executable,'-I','-B','-S','-c',PROGRAM],
                                             cwd=ROOT, input=json.dumps(args), text=True)
            checkpoint, events, attempts = json.loads(output)
            self.assertFalse(attempts)
            return checkpoint, events

        pending, events = run(self.grow(medium('valve')).checkpoint(), None)
        self.assertEqual(events, [-1])
        self.assertEqual(run(pending, 1)[1], [-1])
        learned, events = run(pending, -1)
        self.assertEqual(events, [-1,-1])
        self.assertEqual(run(learned, 0)[1], events)
