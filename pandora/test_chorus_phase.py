import unittest

import numpy as np

from pandora.chorus_phase import END, schedules, score, setup, replay


class PhaseTests(unittest.TestCase):
    def test_fork_preserves_unmodified_branch(self):
        recipe = setup(124, 1)
        expected = replay(recipe, 1, 14, False, count=2)
        actual, swapped = replay(recipe, 1, 14, False, count=2, fork=True)
        np.testing.assert_array_equal(expected, actual)
        np.testing.assert_array_equal(expected[:, :, :2], swapped[:, :, :2])
        self.assertTrue(np.any(expected[:, :, 2:] != swapped[:, :, 2:]))

    def test_only_earlier_phase_moves(self):
        signs = np.arange(1, 11)
        for single, count in [(False, 8), (True, 1)]:
            early, late = schedules(signs, single)
            for x in (early, late):
                np.testing.assert_array_equal(x[x != 0], signs)
                self.assertFalse(x[END+1:].any())
            np.testing.assert_array_equal(early[END-16:], late[END-16:])
            self.assertEqual(np.count_nonzero(early != late), 2*count)
            self.assertEqual(np.flatnonzero(early)[7], END-36)
            self.assertEqual(np.flatnonzero(late)[7], END-28)

    def test_history_can_survive_without_reversal(self):
        x = np.zeros((3, 2, 6, 2))
        x[:, 0, ::2, 0] = 1
        x[:, 1, 1::2, 0] = 1
        blank = np.zeros_like(x)
        wave = score(x, x, blank)
        self.assertEqual(wave["train_shift"], [1, -1]*3)
        x[:, :, 2:, 0] = 0
        x[:, 0, 2:, 1] = 1
        held = score(x, x, blank)
        self.assertEqual(held["rank"], [1]*6)
        self.assertEqual(held["train_shift"][2:], [0]*4)
        self.assertEqual(score(x, blank, x)["rank"], [.5]*6)
