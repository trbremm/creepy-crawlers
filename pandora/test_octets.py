"""Exercise the experimental reader and a live, disconnected four-volume chain."""
import json
import unittest
import numpy as np
from mendel import octets
from volumes.octets import Chain


class TestOctets(unittest.TestCase):
    def setUp(self):
        self.pieces = list(octets.alphabet())

    def test_bounds_and_format(self):
        for bad in ([], self.pieces[:-1], self.pieces*33, ["G=4"]*8, ["action"]*8):
            with self.assertRaises(ValueError):
                octets.write(bad)
        card = octets.write(self.pieces)
        for extra in (dict(format="unknown"), dict(policy="go")):
            with self.assertRaises(ValueError):
                octets.grow(card | extra)

    def test_repeated_and_incomplete(self):
        invalid = [self.pieces[0]]*8
        with self.assertRaises(ValueError):
            octets.grow(octets.write(invalid))
        card = octets.write(self.pieces + invalid + self.pieces[::-1])
        self.assertEqual(octets.read(card), [0,2])
        a,b = octets.grow(card)
        self.assertEqual(a,b)
        chain = Chain([a,b])
        chain.step([.6,0.])
        self.assertFalse(np.array_equal(chain.tissues[0].c, chain.tissues[1].c))

    def test_local_plasticity_restart(self):
        boards = octets.grow(octets.write(self.pieces*4))
        trained, control = Chain(boards), Chain(boards)
        for _ in range(10):
            for chain in (trained,control):
                chain.step([.6,0.])
        first = trained.tissues[0]
        retained = first.pulse(first.origin.mean(0))["retained"]
        self.assertGreater(retained,0)
        for tissue in trained.tissues[1:]:
            np.testing.assert_array_equal(tissue.rest,tissue.original)
        copy = Chain(boards)
        copy.resume(json.loads(json.dumps(trained.snapshot())))
        def replay(chain):
            return [chain.step([.6,0.])[-1] for _ in range(24)]
        trace = replay(trained)
        self.assertEqual(trace,replay(copy))
        self.assertNotEqual(trace,replay(control))
        print("Rest-length change",retained)


if __name__ == "__main__":
    unittest.main()
