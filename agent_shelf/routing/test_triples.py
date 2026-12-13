import json
import unittest
from triples import HOME, score, vote, cases, SYSTEMS


class TripleTest(unittest.TestCase):
    def test_orders(self):
        self.assertEqual(len(set(SYSTEMS)),12)
        self.assertEqual(len({q for _,q,_ in cases(None)}),24)
        self.assertEqual(vote(["ADD","ADD","GAP","MAX","GAP","MAX"]),"MAX")

    def test_replay(self):
        raw = json.loads((HOME/"triples1.json").read_text())
        result = score(raw)
        self.assertEqual(result,json.loads((HOME/"triples-report.json").read_text()))
        for style in ("original","explicit"):
            readers = [r for k,r in result["readers"].items()
                       if k.startswith(style+"_") and not k.endswith("vote")]
            self.assertEqual(len(readers),6)
            self.assertEqual(sum(result[style]["errors"].values()),
                             sum(len(r["misses"]) for r in readers))
        raw.popitem()
        with self.assertRaises(ValueError):
            score(raw)
