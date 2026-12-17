import unittest

import torch

from mendel import chorus
from pandora.mozart_access import images
from pandora.mozart_return import stimuli, N, observe
from volumes.self_return import SelfReturn


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        self.board = chorus.grow(chorus.write(points=32, seed=221, arms=["fixed"]))

    def test_return_cannot_arrive_early(self):
        a = SelfReturn(self.board, 2, 16, 16)
        b = SelfReturn(self.board, 2, 16, 0)
        x = torch.ones(2, 32)
        for _ in range(16):
            a.step(x)
            b.step(x)
            self.assertTrue(torch.equal(a.x, b.x))
        a.step(x)
        b.step(x)
        self.assertFalse(torch.equal(a.x, b.x))

    def test_restore_and_freeze(self):
        a = SelfReturn(self.board, 2, 17, regulate=True)
        b = SelfReturn(self.board, 2, 17, regulate=True)
        x = torch.ones(2, 32)
        for _ in range(27):
            a.step(x, True)
        b.restore(a.save())
        old = b.save()
        self.assertTrue(old["offset"].abs().sum() > 0)
        for _ in range(33):
            self.assertTrue(torch.equal(a.step(x), b.step(x)))
        self.assertTrue(torch.equal(old["gain"], b.gain))
        self.assertTrue(torch.equal(old["terminal"], b.terminal))
        self.assertTrue(torch.equal(old["offset"], b.offset))
        self.assertTrue(torch.equal(old["rest"], b.rest))

    def test_return_redirect_needs_different_past(self):
        a = SelfReturn(self.board, 2, 27, lag=3)
        b = SelfReturn(self.board, 2, 27, lag=3)
        signal = torch.stack([torch.zeros(32), torch.ones(32)])
        for _ in range(3):
            a.step(signal)
            b.step(signal, redirect=[0, 0])
            self.assertTrue(torch.equal(a.x, b.x))
        a.step(signal)
        b.step(signal, redirect=[0, 0])
        self.assertTrue(torch.equal(a.x[0], b.x[0]))
        self.assertFalse(torch.equal(a.x[1], b.x[1]))

    def test_hidden_are_blank_and_ties_fail(self):
        frame = stimuli(images(222))
        self.assertEqual(frame.shape, (9*N, 3, 16))
        self.assertEqual(frame[2*N:, 1:].count_nonzero(), 0)
        r = observe(torch.ones(9*N), torch.ones(9*N, 64))
        self.assertEqual(r["both"], 0)
        self.assertEqual(r["order"], .5)

    def test_order_does_not_imply_single_recognition(self):
        x = torch.tensor([2., 1., 1.15, 1.1, 1., 1., 1., 1., 1.])
        r = observe(x, x[:, None])
        self.assertEqual(r["order"], 1.)
        self.assertEqual(r["nearest"], .5)
        self.assertEqual(r["both"], 0.)
