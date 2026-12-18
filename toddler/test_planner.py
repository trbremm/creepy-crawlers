"""Cross-check Toddler's minimax planner against explicit decision trees."""
from itertools import product
import random
import unittest

from .planner import plan


def panel(*items):
    names = list("abcdefghij"[:len(items[0][0])])
    rows = [dict(when={"test": str(i)}, cost=price, predictions=dict(zip(names, replies)))
            for i, (replies, price) in enumerate(items)]
    return names, rows


def enumerate_trees(names, rows, budget):
    """Enumerate every affordable tree including stopping after any answer."""
    yield len(names), 0, None
    for i, row in enumerate(rows):
        if row["cost"] > budget:
            continue
        groups = {}
        for name in names:
            groups.setdefault(row["predictions"][name], []).append(name)
        remaining = rows[:i] + rows[i+1:]
        branches = [enumerate_trees(group, remaining, budget-row["cost"])
                    for group in groups.values()]
        for outcomes in product(*branches):
            yield (max(r for r, _, _ in outcomes),
                   row["cost"] + max(c for _, c, _ in outcomes), i)


class PlannerTests(unittest.TestCase):
    def test_expensive_split(self):
        names, rows = panel(("0123", 5), ("0011", 1), ("0101", 1))
        for budget in (2, 5, None):
            self.assertEqual(plan(names, rows, budget),
                             dict(index=1, worst_remaining=1, worst_cost=2))
        self.assertEqual(plan(names, rows, 1),
                         dict(index=1, worst_remaining=2, worst_cost=1))
        self.assertEqual(plan(names, rows, 0),
                         dict(index=None, worst_remaining=4, worst_cost=0))
        self.assertEqual(plan(names[:2], rows[1:], 2)["index"], 1)

    def test_stop_on_easy_branch(self):
        names, rows = panel(("00111", 1), ("01000", 2))
        self.assertEqual(plan(names, rows, 3),
                         dict(index=0, worst_remaining=3, worst_cost=1))
        self.assertIsNone(plan(names[2:], rows, None)["index"])
        self.assertIsNone(plan([], [], 0)["index"])

    def test_small_trees(self):
        rng = random.Random(1837)
        for _ in range(60):
            names, rows = panel(*[("".join(rng.choices("012", k=5)), rng.randint(1, 3))
                                  for _ in range(3)])
            for budget in range(7):
                worst, price, index = min(enumerate_trees(names, rows, budget))
                self.assertEqual(plan(names, rows, budget),
                                 dict(index=index, worst_remaining=worst, worst_cost=price))

    def test_bounds(self):
        names, rows = panel(("0123456789", 1))
        self.assertEqual(plan(names, rows*32, None)["index"], 0)
        for args in [(names+["k"], [], None), (names, rows*33, 1),
                     (names, rows, -1), (names, rows, True), (names, rows, 2.5),
                     (names, [dict(rows[0], cost=False)], 1),
                     (names, [dict(rows[0], cost=0)], 1),
                     (names, [dict(rows[0], predictions={})], 1)]:
            with self.assertRaises(ValueError):
                plan(*args)
