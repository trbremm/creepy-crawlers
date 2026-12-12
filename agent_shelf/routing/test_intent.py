"""Offline checks for dispatch controls and the excluded misconfigured pilot."""
import unittest
from intent import *
from score_intent import audit, score, predict
from channel import PAIRS
from collect import VALUES


class TestIntent(unittest.TestCase):
    def test_numeric(self):
        verify()
        self.assertIsNone(calc("BAD", 1, 2))
        old = {tuple(sorted(ab)) for split in VALUES.values() for ab in split+PAIRS}
        pairs = set()
        for key,q,t in questions(None):
            pair = tuple(sorted(operands(q)))
            pairs.add(pair)
            self.assertNotIn(pair, old)
            for op in LABELS:
                self.assertEqual(calc(op,*pair),calc(op,*pair[::-1]))
        self.assertEqual(len(pairs),4)

    def test_pilot_rejected(self):
        key,q,_ = next(questions(None))
        with self.assertRaisesRegex(ValueError, "Incorrect grammar"):
            audit(HOME/"intent1", key, q)

    def test_networks(self):
        with np.load(HOME/"intent1/dispatch.npz") as pilot, np.load(HOME/"intent2/dispatch.npz") as net:
            for name in pilot.files:
                np.testing.assert_array_equal(net[name],pilot[name])
            for s in SEEDS:
                for i,label in enumerate(LABELS):
                    self.assertEqual(predict(net, f"wire_{s}", np.eye(3)[[i]]), label)

    def test_replay(self):
        report = score(HOME/"intent2")
        self.assertEqual(len(report["rows"]),12)
        for row in report["rows"]:
            for name in ("primary","reversed"):
                for s in SEEDS:
                    self.assertEqual(row["operations"][name],row["operations"][name+str(s)])
