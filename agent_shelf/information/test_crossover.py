import json
import unittest
from crossover import HOME, score


class CrossTest(unittest.TestCase):
    def test_replay(self):
        raw = json.loads((HOME/"cross1/raw.json").read_text())
        result = score(raw)
        self.assertEqual(result, json.loads((HOME/"cross-report.json").read_text()))
        for h in result["history"].values():
            self.assertLess(h["noise"], .0001)
            for block in h["blocks"].values():
                self.assertGreater(block["printed"], abs(block["assignment"]))
        for r in result["tape"]:
            x,y,h = r["state"]
            self.assertEqual(r["sent"], h)
            self.assertEqual(r["read"], 1)
            if r["mode"] == "true":
                self.assertEqual(r["written"][1-h], (x,y)[1-h])
                self.assertEqual(r["written"][h], r["value"])
                self.assertEqual(r["moved"], 1-h)
