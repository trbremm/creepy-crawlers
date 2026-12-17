import unittest

import torch

from pandora.mozart_sight import light, make, Sight


class TestSight(unittest.TestCase):
    def test_matched_brightness(self):
        x = light(181, 2, 20)
        torch.testing.assert_close(x[::2], x[1::2].flip(-1))
        self.assertFalse(torch.equal(x, light(181, 1, 20)))

    def test_live_restart_and_freeze(self):
        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        rings, starts, board = make(181)
        def new():
            return Sight(rings, [h[:1] for h in starts], board, 181, 1)
        a = new()
        birth = a.save()
        movie = light(181, 2, 2)[0]
        for frame in movie[:24]:
            a.hear(a.see(frame[None], True), True)
        self.assertFalse(torch.equal(a.w, birth["w"]))
        self.assertFalse(torch.equal(a.terminal, birth["terminal"]))
        b = new()
        b.restore(a.save())
        for frame in movie[24:]:
            a.hear(a.see(frame[None], True), True)
            b.hear(b.see(frame[None], True), True)
            self.assertTrue(torch.equal(a.level, b.level))
        snap = b.save()
        b.hear(b.see(torch.ones(1, 5)))
        self.assertTrue(torch.equal(b.terminal, snap["terminal"]))
        self.assertTrue(torch.equal(b.w, snap["w"]))
