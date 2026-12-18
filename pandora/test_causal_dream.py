"""Audit exposure, graph recovery, and failure outside the training family."""
import unittest
from .causal_dream import ROOT, SEEDS, mendel, questions, offline, totals, truth, trees
from .check_causal_dream import read
from .dream_arrivals import rhythms

HOME=ROOT/"escher/dream"


class Interventions(unittest.TestCase):
    def test_isolation(self):
        board=mendel.grow(mendel.write())
        with self.assertRaises(AssertionError):
            offline(board,[dict(world={},questions=[])],True)
        board["inputs"][0]+=1
        with self.assertRaises(ValueError):
            mendel.check(board)

    def test_all_trees(self):
        cases=list(trees())
        self.assertEqual(len(cases),64)
        for seed in SEEDS:
            data=read(HOME,f"first-{seed}-contacts")
            for r in data["active"]:
                self.assertEqual(sorted(t["port"] for t in r["log"]),[0,1,2,3])
                for event in r["log"]:
                    self.assertEqual(event["port"],event["drive"].index(max(event["drive"])))
                    self.assertEqual(sum(v!=event["base"] for v in event["flash"]),1)
            for tag,worlds,qs in [("first",cases,questions()),
                    ("lag",read(HOME,"lag-worlds")["worlds"],questions(6))]:
                pred=read(HOME,f"{tag}-{seed}-predictions")
                result=totals(pred,worlds,qs)
                self.assertEqual(result["exact"],1536)
                self.assertEqual(result["effects"],result["hits"])
            result=totals(read(HOME,f"lag-{seed}-overlap"),worlds,list(rhythms()))
            self.assertEqual(result["exact"],768)

    def test_contact_transplant(self):
        # Both sealed minds get exactly the same question. The only
        # component exchanged after practice is learned contact efficacy.
        for seed in SEEDS:
            records=read(HOME,f"audit-{seed}")["twins"]
            a,b=(r["saved"] for r in records["probes"])
            q=records["questions"]
            rows=offline(mendel.grow(mendel.write(seed,2)),
                [dict(saved=x,questions=q) for x in (a,dict(a,weights=b["weights"]))],True)
            self.assertEqual(rows[0][0],rows[1][0])
            self.assertNotEqual(rows[0][1],rows[1][1])
            for w,row in zip(records["worlds"],rows):
                self.assertEqual(row,[truth(w,t) for t in q])

    def test_missing_interaction(self):
        for trials in read(HOME,"pairs").values():
            def exact(key,idx):
                return sum(t[key][i]==t["truth"][i] for t in trials for i in idx)
            self.assertEqual([exact(k,[0,1]) for k in ("before","after","cut")],[8,16,8])
            self.assertEqual([exact(k,[2]) for k in ("before","after")],[8,4])


if __name__=="__main__":
    unittest.main()
