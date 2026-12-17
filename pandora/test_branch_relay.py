"""Compare one-way and two-way feedback on the same travelling excitation."""
import json
import subprocess
import sys
import unittest

from mendel.branch_field import grow_relay, relay
from pandora.branch_relay import pair, assay
from pandora.branch_school import PATHS, QUESTIONS
from pandora.test_branch_field import ROOT, CHILD


class Following(unittest.TestCase):
    def test_timing(self):
        ports = [(0, 0, 0), (0, 8, 0), (0, 0, 8), (0, 8, 8)]
        path = [(x, 0, 0) for x in range(10)]
        for route in ('forward', 'all'):
            net = grow_relay(relay(route), ports)
            for _ in range(4):
                net.field.develop(ports[0], [0]*9)
            net.field.settle(QUESTIONS['AB'], cut=True)
            for gap in (1, 2, 3):
                result = pair(net, path, gap)
                self.assertEqual(result, [[1], [] if gap == 2 and route == 'all' else [1]])
                net.tick(())

    def test_disconnected_restart_during_wave(self):
        row = json.loads(PATHS.read_bytes())[51]
        child = CHILD.split('f = Field.restore')[0] + """
from mendel.branch_field import grow_relay
from volumes.branch_field import Relay
net = Relay.restore(args['saved']) if args['saved'] else grow_relay(args['card'], args['ports'])
for port, steps in args['growth']:
    net.field.develop(port, steps)
net.field.settle(args['question'], cut=True)
events = [list(net.tick(map(tuple, active)).values()) for active in args['ticks']]
print(json.dumps([net.checkpoint(), events, attempts]))
"""
        from pandora.branch_school import probes
        path = max((p for i, p, n in probes(row) if i == 2), key=len)
        ticks = [path[max(0,t-2):t+1:2] if t >= 2 else [path[t]] for t in range(len(path))]
        ticks += [[x] for x in path[-2:]]
        growth = [(row['ports'][j//128], list(map(int,row['walks'][k])))
                  for j,k in enumerate(row['order'][:512])]

        def run(frames, saved=None):
            data = dict(saved=saved, card=relay(route), ports=row['ports'], growth=[] if saved else growth,
                        question=QUESTIONS['AC'], ticks=frames)
            out = subprocess.check_output([sys.executable, '-I', '-B', '-S', '-c', child],
                                          cwd=ROOT, input=json.dumps(data).encode())
            state, events, attempts = json.loads(out)
            self.assertEqual(attempts, [])
            return state, events
        for route in ('forward', 'valve', 'open'):
            end, full = run(ticks)
            split = next(i+1 for i, replies in enumerate(full) if replies)
            saved, head = run(ticks[:split])
            self.assertTrue(saved['pending'][0])
            resumed, tail = run(ticks[split:], saved)
            self.assertEqual((end, full), (resumed, head+tail))

    def test_fixture(self):
        expected = json.loads((ROOT/'pandora/results/valves/branch-relay.json').read_bytes())
        rows = json.loads(PATHS.read_bytes())
        for i in (0, 24, 51):
            self.assertEqual(assay(rows[i]), expected[i])

    def test_validate(self):
        for bad in [relay('magic'), relay(lag=True), dict(relay(), answers=[])]:
            with self.assertRaises(ValueError):
                grow_relay(bad, [(i, 0, 0) for i in range(4)])
