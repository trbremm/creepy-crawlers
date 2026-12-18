"""Acceptance and failure probes for the read-only scanner."""
import json
from pathlib import Path
import tempfile
import unittest

from mendel.experiment import ROOT, draft, load
from insight import scan


class Insight(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.genome = load(ROOT/"experiments/genesis-address.json")
        self.book = load(ROOT/"insight/shelf.json")
        self.study = self.book["studies"]["genesis-address"]
        for path in self.genome["sources"] + [r["operation"] for r in self.book["recipes"].values()]:
            self.write(path, "raise RuntimeError('must not execute')")
        self.data = "genesis/lesson-address.json"
        self.write(self.data,load(ROOT/self.data))
        self.write("experiments/site/ignore.json","invalid")
        self.write("experiments/nested/unfinished.json",draft("unfinished","A question",self.data))

    def write(self, name, obj):
        path = self.root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(obj if isinstance(obj,str) else json.dumps(obj),encoding="utf8")

    def audit(self):
        self.write("experiments/genesis-address.json",self.genome)
        self.write("insight/shelf.json",self.book)
        return scan(self.root)["studies"][0]

    def test_diamond_and_reader(self):
        r = self.audit()
        self.assertFalse(r["review"])
        order = [x["recipe"] for x in r["reuse"]["order"]]
        self.assertEqual(len(order),len(set(order)))
        self.assertLess(order.index("tissue"),order.index("family"))
        self.assertEqual(order[-1],"address")
        self.assertEqual(len(r["reader"]["coarse"]["lost"]),9)
        self.assertEqual(r["reader"]["refined"]["pairs"],12)
        self.assertEqual(r["reader"]["refined"]["lost"],[])
        self.assertEqual(r["reader"]["status"],"separated")

    def test_draft_and_corrupt_file(self):
        self.write("experiments/z.json",'{"phase":1,"phase":2}')
        self.audit()
        report = scan(self.root)
        self.assertEqual(report["total"],3)
        self.assertEqual(report["review"],2)
        self.assertIn("control",report["studies"][1]["description"])
        self.assertIn("duplicate field",report["studies"][2]["description"]["file"])

    def test_cut_and_restore(self):
        intact = self.audit()
        (self.root/"volumes/genesis.mjs").unlink()
        blocked = self.audit()
        self.assertEqual(blocked["reuse"]["status"],"blocked")
        self.assertEqual(blocked["reuse"]["gaps"][0]["path"],
                         ["Address comparison","address","trial","practice","recruit","family"])
        self.assertEqual(blocked["reader"],intact["reader"])
        self.write("volumes/genesis.mjs","// restored")
        self.assertEqual(self.audit(),intact)

    def test_cycle_and_wrong_contract(self):
        self.book["recipes"]["tissue"]["requires"]["recruit"] = "learner"
        self.assertIn("cycle",str(self.audit()["reuse"]["gaps"]))
        self.book["recipes"]["tissue"]["requires"] = {}
        self.book["recipes"]["recruit"]["requires"]["tissue"] = "other"
        self.assertIn("converts",str(self.audit()["reuse"]["gaps"]))

    def test_hint_never_counts(self):
        self.study["parts"].pop("Voice tissue")
        self.assertTrue(self.audit()["review"])
        self.book["recipes"]["family"]["operation"] = self.genome["sources"][0]
        self.assertIn("implementation",str(self.audit()["reuse"]["gaps"]))

    def test_no_repeats_leakage_and_failure(self):
        self.write(self.data,[{"waves":[dict(tick=5,distinct=24,name=n,uniqueSingle=i)
                                       for i,n in enumerate(["a","b"])]}])
        self.assertEqual(self.audit()["reader"]["status"],"untested")
        # Repeated unrelated rows cannot rescue two unique conflict rows.
        rows = load(self.root/self.data)
        rows[0]["waves"] += [dict(tick=4,distinct=1,name="a",uniqueSingle=0)] * 2
        self.write(self.data,rows)
        self.assertEqual(self.audit()["reader"]["unrepeated"],[0,1])
        self.study["reader"]["restore"] = "uniqueSingle"
        self.assertEqual(self.audit()["reader"]["status"],"invalid")
        self.study["reader"]["restore"] = "name"
        self.write(self.data,[{"waves":[dict(tick=5,distinct=24,name="a",uniqueSingle=i)
                                       for i in range(2)]}])
        self.assertEqual(self.audit()["reader"]["status"],"conflict")

    def test_static_imports_and_boundary(self):
        self.write("pandora/lesson_address.py","from . import lesson_growth")
        self.write("pandora/lesson_growth.py","from mendel import genesis")
        self.write("mendel/genesis.py","import pandora.lesson_address")
        graph = self.audit()["hints"]["imports"]
        self.assertIn("pandora/lesson_growth.py",graph["pandora/lesson_address.py"])
        self.assertEqual(graph["pandora/lesson_growth.py"],["mendel/genesis.py"])
        with self.assertRaises(ValueError):
            scan(self.root,"../outside")
        self.study["reader"]["source"] = "../outside.json"
        self.assertEqual(self.audit()["reader"]["status"],"invalid")

    def test_repeated_study_and_unrelated_break(self):
        self.audit()
        other = dict(self.genome,id="parallel",parts=["Voice tissue"])
        self.write("experiments/nested/parallel.json",other)
        self.book["studies"]["parallel"] = {"parts":{"Voice tissue":["tissue","pulse"]}}
        self.audit()
        before = scan(self.root)
        self.assertEqual(before["shared_recipes"],{"tissue":2})
        (self.root/"volumes/genesis.mjs").unlink()
        after = scan(self.root)
        self.assertEqual(before["studies"][1:],after["studies"][1:])
        self.assertEqual(after["studies"][0]["reuse"]["status"],"blocked")

    def test_dangling_relation(self):
        self.genome.update(phase="ship",related=["missing-study"])
        self.assertIn("related",self.audit()["description"])

    def test_real_definitions(self):
        result = scan()
        self.assertGreaterEqual(result["total"],21)
        by_id = {r["id"]:r for r in result["studies"]}
        self.assertFalse(by_id["genesis-address"]["review"])
        self.assertEqual(by_id["one-description"]["reuse"]["status"],"mapped")
