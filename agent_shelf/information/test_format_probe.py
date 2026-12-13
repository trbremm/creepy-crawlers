import json
import unittest
from format_probe import HOME, score


class FormatTest(unittest.TestCase):
    def test_examples(self):
        for fresh,name in enumerate(("format","neutral")):
            rows = score(HOME/f"format{fresh+1}",fresh)
            self.assertEqual(json.loads(json.dumps(rows)),json.loads((HOME/f"{name}-report.json").read_text()))
            groups = {tuple(r["key"]):r for r in rows}
            wins = [0,0,0]
            for key,r in groups.items():
                if len(key)==2:
                    self.assertEqual(r["free"],0)
                    self.assertLess(r["reset_delta"] or 0,.0001)
                    continue
                self.assertEqual(r["free"],8)
                tape,order,wrong,first = key
                if not wrong:
                    for i,k in enumerate(((tape,order,True,first),("empty",first),(tape,order,"neutral",first))):
                        if k in groups:
                            wins[i] += r["contrast"] > groups[k]["contrast"]+.001
            self.assertEqual(wins,[8,2,6] if fresh else [8,3,0])
