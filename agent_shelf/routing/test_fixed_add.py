"""Offline replay of fixed-ADD comparisons."""
import json
import unittest
from fixed_add import CELLS, HOME, MENU, NAMES, cases, design, expected, score


class FixedAddTest(unittest.TestCase):
    def test_design(self):
        for split,n in (("diagnostic",2),("fresh",6)):
            prompts = list(design(split))
            self.assertEqual(len(set(s for _,_,s in prompts)),4*n)
            for cell in CELLS:
                orders = [o for c,o,_ in prompts if c==cell]
                self.assertEqual(orders,NAMES if split=="fresh" else ["GAM","GMA"])
            for c,_,s in prompts:
                self.assertEqual(s.count(MENU[0]),1)
                self.assertEqual(MENU[1] in s,c in ("base","max"))
                self.assertEqual(MENU[2] in s,c in ("base","gap"))
        fresh = {k:t for k,_,t in cases("fresh")}
        self.assertEqual(len(fresh),16)
        for k,t in fresh.items():
            if k.endswith("-trail"):
                self.assertEqual(t,fresh[k.replace("-trail","-GAP")])

    def replay(self,split):
        raw = json.loads((HOME/f"fixed-{split}.json").read_text())
        result = score(split,raw)
        self.assertEqual(result,json.loads((HOME/f"fixed-{split}-report.json").read_text()))
        for r in result["cells"].values():
            hits = sum(op==expected(k) for k,v in r["rows"].items() for op in v.values())
            self.assertEqual(hits,r["hits"])
        for name,change in result["comparisons"].items():
            a,b = name.split("_to_")
            self.assertEqual(result["cells"][b]["hits"]-result["cells"][a]["hits"],
                             len(change["gained"])-len(change["lost"]))
        next(iter(raw.values()))["prompt"] += " "
        with self.assertRaises(ValueError):
            score(split,raw)
        return result

    def test_diagnostic(self):
        result = self.replay("diagnostic")
        self.assertNotIn("passing",result)
        self.assertEqual(len(result["archived_long_ADD"]),6)
