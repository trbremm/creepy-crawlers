import json
import unittest

from .contact_lab import LAB, session, partition, train, dna, transplant, measure, noops
from .contact_report import audit


class Interrupted(unittest.TestCase):
    def test_isolated_no_op(self):
        state=json.loads((LAB/"11-grid-pupil.json").read_bytes())
        gene=state["gene"]
        def write(seq):
            r=session(gene,[dict(reset=True,observations=seq,count=0)],state)["saved"]
            self.assertEqual(set(r),{"gene","field","links"})
            self.assertFalse(any(r["field"]["x"]+r["field"]["v"]))
            self.assertAlmostEqual(sum(r["field"]["load"]),27)
            return r
        a,b=write([0,0,1]),write([0,1,1])
        def read(s):
            return session(gene,[dict(observations=[],count=2,gaps=[41,9])],s)["results"][0]
        self.assertEqual(read(a),[[0,0,1],[0,0,0]])
        self.assertEqual(read(b),[[0,0,1],[0,0,1]])
        self.assertEqual(read(transplant(a,b,"side")),read(b))
        self.assertEqual(read(transplant(a,b,"facts")),read(a))
        self.assertEqual(read(transplant(b,a,"side")),read(a))
        self.assertEqual(session(gene,[dict(observations=[],count=0,delay=300)],a)["saved"],a)

    def test_graft_controls(self):
        report=audit("grid-noops")
        self.assertEqual(report["directed"]["side_changed"],2*report["strict"])
        self.assertEqual(report["directed"]["facts_changed"],0)
        self.assertEqual(report["strict"],48)
        for seed in (11,29,47,101,103,107):
            train_rows,exam=noops(seed)
            self.assertEqual(len(train_rows),48)
            self.assertEqual(len(exam),16)
            self.assertTrue(all(r["edits"][0]%2==r["answers"][1][r["edits"][0]//2]
                                for r in exam))

    def test_refit(self):
        report,state=measure(11,"grid")
        self.assertEqual(report,json.loads((LAB/"11-grid.json").read_bytes()))
        self.assertEqual(state,json.loads((LAB/"11-grid-pupil.json").read_bytes()))

    def test_reject(self):
        x=json.loads((LAB/"11-grid-pupil.json").read_bytes())
        y=json.loads((LAB/"29-grid-pupil.json").read_bytes())
        with self.assertRaises(ValueError):
            transplant(x,y,"all")
        with self.assertRaises(ValueError):
            dna.grow(dict(x["gene"],answers=[]))
