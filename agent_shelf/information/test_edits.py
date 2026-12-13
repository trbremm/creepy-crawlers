import json
import unittest
from edits import HOME, replay, answers, edit


class EditTest(unittest.TestCase):
    def test_codes(self):
        actual = replay(HOME/"edit1")
        self.assertEqual(json.loads(json.dumps(actual)),json.loads((HOME/"edit-report.json").read_text()))
        for name,codes in actual["relays"].items():
            for code,variants in codes.items():
                for v in variants.values():
                    for mode,r in v["policies"].items():
                        if mode!="never" or code in ("raw","edges"):
                            self.assertEqual(r["hits"],v["n"])
        for block,rows in actual["readers"]["joins"].items():
            op = block.split("/")[-1]
            self.assertEqual(rows["true"]["hits"],[16,dict(lookup=16,mean=12,difference=12,product=8)[op]])
            for r in rows.values():
                self.assertTrue(all(h<=c for h,c in zip(r["hits"],r["ceiling"])))

    def test_collision(self):
        x,y = (1,0,0,0),(1,1,0,0)
        self.assertEqual(answers(x)[7],answers(y)[7])
        self.assertNotEqual(answers(edit(x,0))[7],answers(edit(y,0))[7])

    def test_votes(self):
        for seed,rows in json.loads((HOME/"equal-votes.json").read_text()).items():
            self.assertEqual(len(rows),16)
            seen = {}
            for r in rows:
                a = tuple(r["signs"])
                b = a if r["agree"] else tuple(-s for s in a)
                key = (b,a) if r["swap"] else (a,b)
                self.assertEqual(seen.setdefault(key,r["output"]),r["output"])
                if r["agree"]:
                    self.assertEqual(r["A"],2)
                elif seed=="0":
                    self.assertEqual(r["ties"],2)
                else:
                    self.assertEqual(r["A"]+r["B"],2)
