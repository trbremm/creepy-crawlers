"""Check timing, shared-prefix restart and the pressure playback intervention."""
import unittest
import numpy as np
from pandora.chorus_rhythm import H, setup, inputs, evolve, targets


class RhythmTest(unittest.TestCase):
    def test_schedule(self):
        board = setup(111, 1)[0]
        old, grid = inputs(board, 2)
        np.testing.assert_array_equal(grid[::16], old[1, ::16])
        for p in (8, 32):
            changed = old.copy()
            changed[1, H:] = 0
            changed[1, H::p] = grid[H::p]
            y = targets(changed)[H:]
            for col, delay in ((-2, 16), (-1, 32)):
                np.testing.assert_array_equal(y[:, col], changed[1, H-delay:-delay])
                self.assertEqual(np.count_nonzero(y[1024:, col]), (H-1024)//p)

    def test_branch_from_shared_state(self):
        recipe = setup(111, 1)
        old, grid = inputs(recipe[0], 2)
        noise = np.random.default_rng(42).normal(0, .02, (256, 600))
        full, _, _, tape = evolve(recipe, 1, None, old[:, :256], noise, "live", record=True)
        _, _, start, _ = evolve(recipe, 1, None, old[:, :128], noise[:128], "live")
        suffix = old[:, 128:256].copy()
        for arm in ("live", "old"):
            x, _, _, _ = evolve(recipe, 1, start, suffix, noise[128:], arm, tape[128:])
            np.testing.assert_array_equal(full[128:], x)
        suffix[1] = grid[128:256]
        live, stale = [evolve(recipe, 1, start, suffix, noise[128:], arm, tape[128:])[1]
                       for arm in ("live", "old")]
        # First extra pulse at index 8. Its activity can return only on the next step.
        np.testing.assert_array_equal(live[:9], stale[:9])
        self.assertFalse(np.array_equal(live[9], stale[9]))
