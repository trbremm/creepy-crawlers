"""Check that duplicate packets do not advance the trained field."""
import unittest
import numpy as np
import torch
from bolt_effort_replay import simulate, fp
from bolt_effort_twin import twin
from bolt_effort_worst_direction import probe
from bolt_effort_input_response import response


class FreshnessCheck(unittest.TestCase):
    def test_duplicates_hold_state(self):
        part = fp.load('effort_lp94_s1')
        u = torch.tensor([[0., .5, .5, .5, 0.]], dtype=torch.float32)
        base, _ = simulate(part, u, torch.ones_like(u, dtype=torch.bool), 1., 11)
        repeated = torch.repeat_interleave(u, 2, dim=1)
        mask = torch.tensor([[True, False]*u.shape[1]])
        actual, _ = simulate(part, repeated, mask, 1., 11)
        np.testing.assert_allclose(actual[:, ::2], base, atol=1e-7)
        np.testing.assert_allclose(actual[:, 1::2], base, atol=1e-7)

    def test_twin_does_not_count_stale_updates(self):
        part = fp.load('effort_lp94_s1')
        u = torch.zeros((1, 60))
        fresh = torch.zeros((1, 60), dtype=torch.bool)
        fresh[:, :40] = True
        result = twin(part, u, fresh, 1., 11)
        self.assertIsNone(result[1][0])
        self.assertIsNone(result[5][0])
        self.assertIsNone(result[10][0])

    def test_singular_direction_predicts_first_step(self):
        part = fp.load('effort_lp94_s1')
        u = torch.full((1, 60), .25)
        fresh = torch.ones((1, 60), dtype=torch.bool)
        ratios, singular, _ = probe(part, u, fresh, 1., 11)
        self.assertAlmostEqual(ratios[1][0], singular[0], delta=.001)
        self.assertIsNotNone(ratios[10][0])

    def test_input_pulse_crosses_field_after_one_update(self):
        part = fp.load('effort_lp94_s1')
        u = torch.zeros((1, 60))
        fresh = torch.ones((1, 60), dtype=torch.bool)
        measured = response(part, u, fresh, 1., 11)
        self.assertEqual(measured[1][0]['state_l2'], 0.)
        self.assertGreater(measured[2][0]['state_l2'], 0.)


if __name__ == '__main__': unittest.main()
