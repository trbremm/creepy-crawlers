"""L19 screen across fresh seeds. L214 requires an isolated address swap."""
from collections import Counter
import unittest

from .chronos_worlds import worlds


class ChronosWorlds(unittest.TestCase):
    def test_schedule(self):
        starts = set()
        for seed in range(100):
            w = worlds(seed)
            self.assertEqual(w, worlds(seed))
            self.assertEqual(set(w), set("regular irregular weak silence omit repeat delayed opposite".split()))
            self.assertLess(sum(x["ticks"] for x in w.values()), 11000)
            self.assertEqual(w["silence"], dict(ticks=w["regular"]["ticks"], hits=[]))
            for name, stream in w.items():
                hits = stream["hits"]
                if name == "silence":
                    continue
                self.assertEqual(hits, sorted(hits))
                self.assertEqual(len(hits), len({(t, c) for t, c, _ in hits}))
                self.assertTrue(all(c in range(8) and (a == 1 or name == "weak" and a == .5)
                                    for t, c, a in hits))
                self.assertIn(hits[0][0], range(80, 141))
                starts.add(hits[0][0])
                self.assertGreaterEqual(stream["ticks"] - hits[-1][0] - 1, 110)
            for name in ("regular", "irregular"):
                h = w[name]["hits"]
                self.assertEqual(Counter(c for _, c, _ in h), Counter(list(range(8))*4))
                gaps = [b[0]-a[0] for a, b in zip(h, h[1:])]
                self.assertEqual(set(gaps), {20} if name == "regular" else {0, 1, 2, 6, 12, 24})
            self.assertEqual(w["weak"]["hits"], [[t, c, (.5, 1)[i % 2]]
                for i, (t, c, _) in enumerate(w["irregular"]["hits"])])
            self.assertEqual(w["weak"]["ticks"], w["irregular"]["ticks"])
        self.assertGreater(len(starts), 1)

    def test_counterfactuals(self):
        for seed in (11, 29, 47, 101):
            w = worlds(seed)
            first = w["omit"]["hits"]
            self.assertEqual(sorted(c for _, c, _ in first), list(range(8)))
            self.assertTrue(all(b[0]-a[0] >= 122 for a, b in zip(first, first[1:])))
            for name, gap, shift in (("repeat", 6, 0), ("delayed", 12, 0), ("opposite", 6, 4)):
                self.assertEqual(w[name]["ticks"], w["omit"]["ticks"])
                self.assertEqual(w[name]["hits"][::2], first)
                self.assertEqual(w[name]["hits"][1::2],
                                 [[t+gap, (c+shift) % 8, 1] for t, c, _ in first])
