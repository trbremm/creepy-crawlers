"""Run python -m unittest erasure.rest.test_school erasure.fatigue.test_default."""
import json
import unittest
from unittest.mock import patch
import numpy as np
from .school import ch, fit, examples, PART, HERE, DENSITIES


class RestSchool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ch.torch.set_num_threads(1)
        cls.fitted = json.loads((HERE/"readout.json").read_text(encoding="utf8"))

    def test_from_labels_only(self):
        rows = list(examples())
        with patch.object(ch, "LATCH_ON", .625), patch.object(ch, "LATCH_OFF", .25):
            changed = list(examples())
        with patch.object(ch, "Latch", side_effect=AssertionError), \
                patch.object(ch, "LATCH_ON", None), patch.object(ch, "LATCH_OFF", None):
            self.assertEqual(self.fitted, fit(rows))
            alt = fit(changed)
            self.assertEqual((alt["on"], alt["off"]), (.625, .25))
            rng = np.random.default_rng(461)
            c = ch.FeedbackLatch(1, 1, rng, PART, (alt["on"], alt["off"], alt["gain"]))
            self.assertEqual([c.step(np.array([x]))[0] for x in (.7,.45,.2)], [1,1,0])
            old = ch.make_latch(ch.DEFAULT_LATCH, 1, 1, np.random.default_rng(461))
            self.assertEqual([old.step(np.array([x]))[0] for x in (.7,.45,.2)], [0,0,0])
        with self.assertRaises(ValueError):
            fit(rows + changed)

    def test_gain_responds_to_arrows(self):
        contrast = ch.FeedbackLatch.contrast
        with patch.object(ch.FeedbackLatch, "contrast", lambda *args: .5 * contrast(*args)):
            weak = fit(examples())
        self.assertAlmostEqual(weak["gain"], 2 * self.fitted["gain"], delta=1)

    def test_crossings_and_cut(self):
        self.assertEqual(self.fitted["part"], PART)
        for m in DENSITIES:
            rng = np.random.default_rng(451 + int(m * 10))
            c = ch.make_latch(ch.DEFAULT_LATCH, 2, m, rng)
            np.testing.assert_array_equal(c.step(np.array([0.,1.])), [0,1])
            for _ in range(10):
                np.testing.assert_array_equal(c.step(np.array([.75,.15])), [0,1])
            x = np.array([.750001,.149999])
            with patch.object(c.cell, "step", return_value=np.zeros(4)):
                np.testing.assert_array_equal(c.step(x), [0,1])
            np.testing.assert_array_equal(c.step(x), [1,0])
            c.gain = 1.
            out = c.step(x[::-1])
            self.assertTrue(np.all((out > 0) & (out < 1)))

    def test_missing_readout(self):
        with patch("pathlib.Path.read_text", side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                ch.make_latch(ch.DEFAULT_LATCH, 1, 1, None)
