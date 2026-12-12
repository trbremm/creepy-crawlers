"""Offline cross-checks, including explicit enumeration of random retries."""
from itertools import permutations
import unittest
from director import *


class DirectorChecks(unittest.TestCase):
    def test_scoring(self):
        self.assertIsNone(parse("2 + 7 = 9"))
        self.assertEqual(parse(" 9\n"), 9)
        self.assertIsNone(parse("-4"))
        self.assertEqual(vote([None, 5, 6]), 5)
        self.assertEqual(vote([2, 4, 4]), 4)
        self.assertIsNone(vote([None]*3))

    def test_separation(self):
        numbers = [set((min(a,b), max(a,b)) for a,b in pairs)
                   for pairs in __import__("collect").VALUES.values()]
        for a,b in permutations(numbers,2):
            self.assertFalse(a & b)
        self.assertEqual(words("Add 13 and 9."), words("Add 1 and 2."))
        for split in ("train", "matched", "transfer"):
            for _, question, _ in cases(split):
                self.assertEqual(sorted(manual(question)), [0,1,2])

    def test_training(self):
        x = np.eye(3)
        for seed in SEEDS:
            self.assertEqual(forward(x, *train(x,x,seed))[1].argmax(1).tolist(), [0,1,2])

    def test_saved_run(self):
        folder = HOME/"first"
        if not (folder/"report.json").exists():
            self.skipTest("Run still collecting")
        report = json.loads((folder/"report.json").read_text())
        for split, data in report.items():
            for row, (_,q,target) in zip(data["trace"], cases(split), strict=True):
                self.assertEqual(row["question"], q)
                a = row["answers"][:3]
                orders = list(permutations(range(3)))
                rescues = sum(a[i]!=target and a[j]==target for i,j,_ in orders)
                self.assertAlmostEqual(row["recover"]["random"], rescues/6)
                for name, order in row["orders"].items():
                    self.assertEqual(row["hits"][name]+row["recover"][name],
                                     int(target in [a[i] for i in order[:2]]))
                self.assertEqual(row["hits"]["ceiling"], int(target in a))
        rows = list(records(folder, "train"))
        questions = [r[1] for r in rows]
        expected = sorted(set.union(*map(words, questions)))
        x = features(questions,expected)
        y = np.array([[a == t for a in replies[:3]] for _,_,t,replies,_ in rows])
        with np.load(folder/"frozen.npz") as net:
            self.assertEqual(net["vocab"].tolist(), expected)
            for seed in SEEDS:
                for i, weights in enumerate(train(x,y,seed)):
                    np.testing.assert_allclose(net[f"{seed}_{i}"], weights)
