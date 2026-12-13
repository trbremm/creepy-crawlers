"""Check the frozen organ and its intervention boundaries independently."""
import json
import math
import unittest

import organ as o
import organ_focus as focus


class TestOrgan(unittest.TestCase):
    def test_confirmation(self):
        records = json.loads((focus.TRIAL / "raw.json").read_text())["records"]
        self.assertEqual(len(records), 96)
        self.assertTrue(set(sum(o.TEST + [o.ABC], ())).isdisjoint(sum(focus.NAMES, ())))
        tree = json.loads((o.ORGAN / "frozen.json").read_text())["pair"]
        failures = []
        for i, names in enumerate(focus.NAMES):
            for b in (0, 1):
                start = 8*i + 4 + 2*b
                rows = records[start:start+2]
                calls = []

                def score(p):
                    calls.append(p)
                    r = rows[len(calls)-1]
                    self.assertEqual(p, r["prompt"])
                    return math.log(r["p1"] / r["p0"])

                bit = focus.read_middle(o.scene(names, (0,b,1)), score, tree)
                self.assertEqual(len(calls), 2)
                if bit != b:
                    failures.append((names, b))
        self.assertEqual(failures, [(("rain", "snow", "wind"), 1)])

    def test_freeze(self):
        self.assertEqual(o.train(), json.loads((o.ORGAN / "frozen.json").read_text()))
        self.assertEqual(len(set(o.prompts())), 120)
        self.assertTrue(all(set(o.ABC).isdisjoint(names) for names in o.TEST))

    def test_worlds(self):
        for names, target in o.experiments():
            for a, b, c in o.CUBE:
                p = o.scene(names, (a, b, c), target)
                self.assertEqual(o.branches(p, "pair"),
                                 [o.scene(names, (a,b,z), target) for z in range(2)])
                self.assertEqual(o.branches(p, "four"),
                                 [o.scene(names, (x,b,z), target) for x in range(2) for z in range(2)])

    def test_port(self):
        bank = o.archive(o.ORGAN / "trial/raw.json")
        trees = json.loads((o.ORGAN / "frozen.json").read_text())
        for n, t in o.experiments():
            for a, b, c in o.CUBE:
                p = o.scene(n, (a,b,c), t)
                for mode in ("pair", "four"):
                    aa = [a] if mode == "pair" else [0,1]
                    deltas = [bank[o.scene(n, (i,b,1), t)] - bank[o.scene(n, (i,b,0), t)] for i in aa]
                    for swap in (True, False):
                        value = sum(deltas) / len(aa) * (-1 if swap else 1)
                        self.assertEqual(o.run(bank, trees, p, mode, swap), int(value >= trees[mode][1]))


if __name__ == "__main__":
    unittest.main()
