"""Offline mechanism checks. No grade enters the field."""

import unittest
from .bud_life import Growing, Unary, anatomy, np, torch, inherit, setup
from volumes.somatic_buds import LIMIT
from volumes.simmer import Pool


class Development(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.K, self.F, _, _ = anatomy()
        self.c = Unary(self.F)

    def form(self, names):
        n = len(names)
        return Growing(
            self.c, self.K, self.F, 543, [[0, 0]] * n, np.zeros((n, len(self.K))), names
        )

    def test_fixed_host(self):
        h = self.form(["fixed"])
        old = Pool(
            self.c,
            self.K,
            self.F,
            543,
            [[0, 0]],
            np.zeros((1, len(self.K))),
            [False],
            "cpu",
        )
        for t in range(50):
            x = torch.tensor([0.1, -0.05]) if t < 15 else torch.zeros(2)
            h.wave(x)
            old.excite(x)
            torch.testing.assert_close(
                h.strain.flatten(), old.strain.flatten(), atol=2e-5, rtol=0
            )

    def test_independent_pressures(self):
        h = self.form(["fixed", "genome", "tissue", "both"])
        j = self.c.docks[0]
        h.signal[:, j] = 0.8
        h.bend[:, j] = 1
        h.accum[:, j] = 0.8
        h.charge[:, 0] = 0.8
        h.learn(torch.ones(4))
        self.assertEqual(h.count.tolist(), [0, 0, 1, 1])
        self.assertEqual(h.lengths[:, 0].tolist(), [0, 1, 0, 1])
        self.assertTrue((h.bend[:, j] == 1).all())
        self.assertTrue((h.bend[:, h.n :] == 0).all())
        h.x[2, h.n] = 1
        h.wave(torch.zeros(2))
        self.assertNotEqual(float(h.x[2, j]), 0)
        self.assertEqual(float(h.x[3, j]), 0)
        h.accum[2, h.n] = 1.01
        h.learn(torch.zeros(4))
        self.assertEqual(h.parents[2, 1], h.n)

    def test_cap(self):
        h = self.form(["tissue"])
        for _ in range(LIMIT + 1):
            h.accum[0, 2] = 1
            h.learn(torch.zeros(1))
        self.assertEqual(int(h.count[0]), LIMIT)
        self.assertEqual(int(h.denied[0]), 1)

    def test_inheritance(self):
        h, n = setup(0, None)
        h.bend[:, h.docks] = torch.tensor([1.0, -0.5])
        h.rest[2 * n.index("both") + 1, 0, 0, h.docks[0]] = -1
        saved = inherit(h, n)
        child, n = setup(1, saved["families"])
        for i, k in enumerate(n):
            pair = child.bend[2 * i, h.docks]
            if k in ["neither", "strand"]:
                self.assertEqual(pair.count_nonzero(), 0)
            elif k == "inverted":
                torch.testing.assert_close(pair, torch.tensor([-0.2, 0.1]))
            elif k == "swapped":
                torch.testing.assert_close(pair, torch.tensor([-0.2, -0.1]))
        self.assertEqual(child.bend.abs().gt(0.201).sum(), 0)
