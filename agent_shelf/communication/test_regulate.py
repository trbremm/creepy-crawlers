import unittest

from .fringes import compile_contexts, grow, route, stream
from .regulate import GRID, delayed, paths
from .sharing import PAIRS, addresses, replay


class Regulation(unittest.TestCase):
    def test_truncation(self):
        for mode in ("uniform", "cycles"):
            for seed in (301, 302, 303):
                data = stream(seed)
                for threshold, tree in zip(
                    GRID, paths(data[:192], data[192:288], mode), strict=True
                ):
                    self.assertEqual(
                        tree, grow(data[:192], data[192:288], mode, threshold=threshold)
                    )

    def test_prior_only(self):
        def scores(winner):
            return [
                dict(calibration=int(j == winner), depth=0, correct=999 - j)
                for j in range(len(GRID))
            ]

        self.assertEqual(delayed([scores(5), scores(3), scores(12)], 0), [0, 5, 3])

    def test_separate_addresses(self):
        data = stream(11)
        tree = grow(data[:384], data[384:512], "uniform")
        contexts = compile_contexts(tree, data)
        mapping = addresses(contexts)
        self.assertEqual(mapping, [0, 1, 0, 1])
        replies = [[str(pair[tree[i]["column"]]) for pair in PAIRS] for i in mapping]
        self.assertEqual(replay(tree, data[512:], replies)["correct"], 2048)
        for i in (1, 2, 3):
            count = sum(route(tree, r) == i for r in data[512:])
            self.assertGreater(count, 0)
            self.assertEqual(replay(tree, data[512:], replies, i)["correct"], 2048 - count * 8)
        contexts[2]["prompt"] += "new evidence"
        self.assertEqual(addresses(contexts), [0, 1, 2, 1])
