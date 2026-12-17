import unittest

import numpy as np
import torch

from pandora.mozart_access import PAIRS, images, show, score, strip, warm, one_cue
from volumes.reminder import Junction


class TestReminder(unittest.TestCase):
    def setUp(self):
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)

    def test_equal_brightness_and_no_partner_in_cue(self):
        p = images(191, 1)
        self.assertTrue((p.sum(-1) == 0).all())
        idx = torch.cat((torch.zeros(4, 1, dtype=torch.long), PAIRS), 1)
        full = show(p.repeat_interleave(4, 0), idx)
        self.assertTrue((full[:, 0] == full[0, 0]).all())
        self.assertTrue(torch.equal(full[0, 2], full[2, 2]))
        self.assertFalse(torch.equal(full[0, 1], full[2, 1]))

    def test_cut_is_original_ring(self):
        rings = [strip(7, 191+i, 1.) for i in range(3)]
        starts = [warm(r, 7) for r in rings]
        net = Junction(rings, starts)
        h = starts[0]
        for _ in range(8):
            h, _ = rings[0].step(h, rings[0].arrows(h)[:, -1:])
            net.step(torch.zeros(4, 3, 16))
            torch.testing.assert_close(net.h[0], h)

    def test_perfect_and_absent_recall(self):
        target = np.concatenate((PAIRS.numpy(), 1-PAIRS.numpy()))
        templates = np.zeros((8, 4, 3, 16))
        templates[:, :, 1:, 0] = PAIRS.numpy()
        x = templates[np.arange(8), 2*target[:, 0]+target[:, 1]]
        z = np.ones((8, 3))
        refs = templates, np.ones((8, 4, 3)), templates
        yes = score((x, z, x), refs, target)
        no = score((x*0, z, x*0), refs, target)
        for key in ("paired_state", "paired_current", "joint"):
            self.assertEqual(yes[key], 1)
            self.assertEqual(no[key], .25)
        self.assertEqual(yes["phase_ABC"], .25)
        self.assertEqual(yes["swap_B"], 1.)
        self.assertEqual(one_cue(x, 0*x, templates, target), .5625)
        self.assertEqual(one_cue(x, x, templates, target), .25)
        self.assertEqual(one_cue(x, .5*np.ones_like(x), templates, target), 1.)
