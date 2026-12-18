import unittest

from .chronos_score import score


class EventDelivery(unittest.TestCase):
    def test_silence(self):
        self.assertEqual(score([], [], 3), dict(
            expected=0, hits=0, misses=0, extras=0, exact=True,
            orderErrors=0, absLagError=0, f1=1.0))
        self.assertEqual(score([[0, 0]], [], 3)["f1"], 0)
        self.assertEqual(score([], [[3, 0]], 3)["extras"], 1)

    def test_duplicate(self):
        r = score([[2, 1]], [[5, 1], [5, 1]], 3)
        self.assertEqual((r["hits"], r["extras"], r["f1"]), (1, 1, 2/3))
        self.assertFalse(r["exact"])

    def test_reordered_or_collapsed(self):
        for later in (4, 5):
            r = score([[0, 0], [1, 1]], [[later, 1], [5, 0]], 4)
            self.assertEqual((r["hits"], r["orderErrors"]), (2, 1))
            self.assertFalse(r["exact"])

    def test_omitted_and_wrong_channel(self):
        r = score([[0, 0], [1, 1], [2, 2]], [[4, 2], [5, 0], [5, 3]], 4)
        self.assertEqual((r["misses"], r["extras"], r["orderErrors"]), (1, 1, 1))
        self.assertFalse(r["exact"])

    def test_shifted_repeat(self):
        # A nearest match for the first input would steal the second's only hit.
        truth = [[1, 0], [3, 0]]
        emitted = [[3, 0], [5, 0]]
        r = score(truth, emitted, 4)
        self.assertEqual((r["hits"], r["absLagError"], r["exact"]), (2, 4, True))
        self.assertEqual(score(truth, emitted, 4, slack=1)["hits"], 1)
        self.assertEqual(score(truth, emitted, 2, slack=0)["absLagError"], 0)

    def test_simultaneous(self):
        for a, b in ((0, 1), (1, 0)):
            truth = [[1, a], [1, b], [2, 2]]
            self.assertTrue(score(truth, [[4, 1], [4, 0], [5, 2]], 3)["exact"])
            r = score(truth, [[3, 1], [5, 2], [6, 0]], 3)
            self.assertEqual(r["orderErrors"], 1)

    def test_early_extra_and_late_extra(self):
        r = score([[2, 1]], [[2, 1], [5, 1], [8, 1]], 3)
        self.assertEqual((r["hits"], r["extras"], r["absLagError"]), (1, 2, 0))
