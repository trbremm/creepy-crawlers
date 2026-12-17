"""Disconnected twin interventions and restart on the live boundary."""
import json
import unittest
import numpy as np
from pandora.chorus_return import setup
from volumes.chorus_return import Boundary
from volumes.chorus_outer import calibrate, sensitivity
from volumes.chorus_slow import signals


class ReturnTest(unittest.TestCase):
    def setUp(self):
        self.recipe = setup(101, 0)
        self.samples = signals(self.recipe[0], 2, 512, (1, 16)).T
        self.noise = np.random.default_rng([101, 2, 93]).standard_normal((512, 600))*.02

    def test_local_intervention(self):
        cell = Boundary(*self.recipe)
        for t in range(256):
            cell.step(self.samples[t], self.noise[t])
        saved = cell.checkpoint()
        tape = np.abs(cell.x)
        j = int(tape.argmin())
        for arm in ("live", "input", "tape"):
            cell.restore(saved)
            g, drive = cell.step(self.samples[256], self.noise[256], arm, tape)
            cell.restore(saved)
            cell.x[j] = 1.
            h, changed = cell.step(self.samples[256], self.noise[256], arm, tape)
            if arm == "live":
                np.testing.assert_array_equal(np.flatnonzero(changed != drive), [j])
                np.testing.assert_array_equal(np.flatnonzero((h != g).any(0)), [j])
                self.assertTrue((h[:, j] < g[:, j]).all())
            else:
                np.testing.assert_array_equal(h, g)
                np.testing.assert_array_equal(changed, drive)

    def test_restart_across_exchange(self):
        self.samples[256:] = self.samples[256:, ::-1].copy()
        cell = Boundary(*self.recipe)
        for t in range(512):
            if t == 321:
                restored = Boundary(*setup(101, 0))
                restored.restore(json.loads(json.dumps(cell.checkpoint())))
            gain, drive = cell.step(self.samples[t], self.noise[t])
            if t >= 321:
                other, d = restored.step(self.samples[t], self.noise[t])
                np.testing.assert_array_equal(gain, other)
                np.testing.assert_array_equal(drive, d)
                np.testing.assert_array_equal(cell.x, restored.x)

    def test_cut_and_freeze(self):
        cal = signals(self.recipe[0], 3, 4096, (1, 16))
        expected = calibrate(np.hstack((cal, self.samples.T)))[4096:]
        for arm in ("input", "frozen"):
            cell = Boundary(*self.recipe)
            for t, sample in enumerate(self.samples):
                gain, _ = cell.step(sample, self.noise[t], arm)
                load = expected[t] if arm == "input" else self.recipe[2]
                np.testing.assert_array_equal(gain[:, 0], sensitivity(load))
