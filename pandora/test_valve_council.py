"""Question arrival, collisions, local propagation and restart."""
import json
import os
import subprocess
import sys
import unittest

from mendel.branch_field import grow_question, question
from pandora.test_branch_field import ROOT, CHILD
from pandora.valve_council import PATHS, QUESTIONS, assay, first_walks, run


class Council(unittest.TestCase):
    def test_supply(self):
        for bad in (question('oracle'), dict(question(), source=3)):
            with self.assertRaises(ValueError):
                grow_question(bad, [(i, 0, 0) for i in range(4)])

    def test_ambiguity(self):
        ports = [(0,i*8,0) for i in range(4)]
        net = grow_question(question(), ports)
        for _ in range(4):
            net.field.develop(ports[0], [0]*8)
        path = [(i,0,0) for i in range(9)]
        first, later = QUESTIONS['AB'], tuple(-v for v in QUESTIONS['AB'])
        self.assertTrue(run(net, path, path, 0, first, later)[2])
        self.assertEqual(run(net, path, path, 2, first, later)[0], [[(3, 1)], [(5, -1)]])
        self.assertEqual(net.previous, {})

    def test_isolated_switch(self):
        row = json.loads(PATHS.read_bytes())[48]
        child = CHILD.split('f = Field.restore')[0] + """
from mendel.branch_field import grow_question
from volumes.branch_field import QuestionRelay
net = QuestionRelay.restore(args['state']) if args['state'] else grow_question(args['card'], args['ports'])
for port, steps in args['train']:
    net.field.develop(port, steps)
events = []
for q, sites in args['ticks']:
    net.field.settle(q, cut=True)
    events.append(sorted(net.tick(map(tuple, sites)).items()))
print(json.dumps([net.checkpoint(), events, attempts]))
"""
        walks = first_walks(row)
        a,b = walks[:2]
        frames = [(QUESTIONS['AB' if t < 2 else 'AC'], list({*a[t:t+1], *b[t-2:t-1]} if t>=2
                                                          else a[t:t+1]))
                  for t in range(max(len(a),len(b)+2))]
        def launch(ticks, state=None):
            growth = [] if state else [(row['ports'][j//128],list(map(int,row['walks'][idx])))
                                        for j,idx in enumerate(row['order'][:512])]
            data = dict(state=state, card=question(), ports=row['ports'], train=growth, ticks=ticks)
            raw = subprocess.check_output([sys.executable,'-I','-B','-S','-c',child],
                                          cwd=ROOT, input=json.dumps(data).encode())
            checkpoint, events, attempts = json.loads(raw)
            self.assertEqual(attempts, [])
            return checkpoint, events
        end, full = launch(frames)
        state, head = launch(frames[:2])
        self.assertTrue(state['previous'])
        restored, tail = launch(frames[2:], state)
        self.assertEqual((end, full), (restored, head+tail))
        self.assertTrue(any(full))

    def test_scores(self):
        data = json.loads((ROOT/'pandora/results/valves/valve-trace.json').read_bytes())
        baseline = json.loads((ROOT/'pandora/results/valves/valve-council.json').read_bytes())
        for row in data:
            for t in row['counts'].values():
                self.assertEqual(t['launch'] + t['late_only'], t['arrival'] + t['early_only'])
                self.assertEqual(t['arrival'], t['solo'] - t['lost'] + t['rescued'])
        for original, trace in zip(baseline, data[48:], strict=True):
            for key, counts in original['counts'].items():
                if key.startswith('valve/'):
                    self.assertEqual(trace['counts'][key], counts)
        for i in (0, 24, 48):
            row = json.loads(PATHS.read_bytes())[i]
            measured = assay(row, ('valve','+valve','+forward','+all','+flip'))
            self.assertEqual(json.loads(json.dumps(measured)), data[i])

    def test_continuous_evidence(self):
        rows = json.loads((ROOT/'pandora/results/valves/valve-continuous.json').read_bytes())
        self.assertEqual([r['seed'] for r in rows], list(range(237,261)))
        for r in rows:
            self.assertEqual(r['arms']['valve'], r['arms']['forward'])
            for arm in r['arms'].values():
                self.assertEqual(arm['hit'] + arm['missed'], 1536)
        self.assertEqual(sum(r['arms']['valve']['hit'] for r in rows), 35883)
        from pandora import valve_continuous as continuous
        base = json.loads((ROOT/'pandora/results/valves/valve_chorus.json').read_bytes())
        self.assertEqual([r['arms']['original'] for r in rows],
                         [r['results']['valve_site'] for r in base])
        self.assertEqual(continuous.assay(continuous.load_chorus(), json.loads(PATHS.read_bytes())[48]), rows[0])
        if os.getenv('VALVE_CHORUS'):
            from pandora import valve_continuous as continuous
            source = continuous.Path(os.environ['VALVE_CHORUS'])
            partner = continuous.load_chorus(source)
            base = json.loads((source/'log/2026-12-17/valve_chorus.json').read_bytes())
            self.assertEqual([r['arms']['original'] for r in rows],
                             [r['results']['valve_site'] for r in base])
            self.assertEqual(continuous.assay(partner, json.loads(PATHS.read_bytes())[48]), rows[0])
