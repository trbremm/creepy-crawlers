import json
import unittest
from .seebug_difficulty import ROOT, collect, prepare, panel, worker, dna
from .meaning import pair


class Difficulty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.law = json.loads((ROOT/"school.json").read_bytes())
        cls.data = json.loads((ROOT/"comparison.json").read_bytes())

    def test_distance_is_not_length(self):
        for ramp in (True,False):
            for i,(s,cue) in enumerate(panel(29,ramp)):
                self.assertEqual(len(s),13)
                last = next(j for j in range(1,len(s)) if pair(s[-j]) != pair(s[-j-1]))
                self.assertEqual(last,(1,4,8,12)[i//24] if ramp else 1)

    def test_no_answer_port(self):
        gene = dna.familiarity(29)
        gene["familiarity"]["damage"] = True
        with self.assertRaises(ValueError):
            dna.grow(gene)
        for name in self.data:
            state = json.loads((ROOT/f"{name}.json").read_bytes())
            self.assertEqual(state["checks"]["gain"],self.law["gain"])
            for bank in state["checks"]["probes"]:
                self.assertTrue(0 < len(bank) <= 12)
                for probe in bank:
                    self.assertEqual(set(probe), {"x","stop"})

    def test_survey_does_not_change_live_state(self):
        state = prepare(collect(29),self.law,"intact","use")
        with worker(state) as c:
            before = c(save=True)
            c(survey=[dict(stream=s,cue=k) for s,k in panel(29,True)[:3]])
            self.assertEqual(before,c(save=True))

    def test_crossed_challenge(self):
        self.assertEqual(self.law["samples"], [32,32])
        self.assertLess(self.law["gain"][0],0)
        self.assertGreater(self.law["gain"][1],0)
        for a,b in (("easy","hard"), ("damage","both")):
            left,right = [self.data[n]["use"]["survey"] for n in (a,b)]
            self.assertEqual(left["lost"],right["lost"])
            self.assertEqual(left["before"],right["before"])
            self.assertEqual(left["success"][0],right["success"][0])
        self.assertEqual(self.data["hard"]["use"]["survey"]["lost"],[0])
        self.assertGreater(self.data["damage"]["use"]["survey"]["lost"][0],0)
        self.assertIn("restart", self.data["both"]["use"])
        self.assertTrue(all(len(d["use"]["walk"])==4 for d in self.data.values()))

    def test_isolated_decision(self):
        pair = json.loads((ROOT/"intervention.json").read_bytes())
        for i,probe in enumerate(pair):
            a,b = probe["normal"],probe["exchange"]
            self.assertEqual(a["reply"],b["reply"])
            self.assertEqual(a["event"]["size"],b["event"]["size"])
            self.assertEqual(a["event"]["before"],bool(i))
            self.assertTrue(a["event"]["active"])
            self.assertFalse(b["event"]["active"])

    def test_risk_precedes_changed_decisions(self):
        graded = json.loads((ROOT/"graded/comparison.json").read_bytes())
        self.assertEqual(graded["stable"]["use"]["states"],[608,0,0])
        partial = graded["partial"]["use"]
        seen = partial["survey"]["initial"]
        self.assertEqual(seen["lost"],0)
        self.assertGreater(seen["risk"],seen["peak"])
        self.assertTrue(partial["first"]["longSearch"])
        self.assertTrue(partial["first"]["proposed"])
        self.assertFalse(partial["first"]["active"])
        self.assertGreater(graded["severe"]["use"]["caps"],0)
        for group in graded.values():
            self.assertEqual(len(group["use"]["walk"]),4)
            self.assertFalse(any(group["use"]["active"]))

    def test_matched_practice_orders(self):
        graded = ROOT/"graded"
        orders = json.loads((graded/"orders.json").read_bytes())
        orders["337700"] = json.loads((graded/"extended.json").read_bytes())["severe"]
        self.assertEqual(set(orders), {"337700","337701","337702"})
        base = json.loads((graded/"severe.json").read_bytes())
        for pair in orders.values():
            for arm in ("use","cut"):
                r = pair[arm]
                self.assertEqual(r["state"]["checks"], base["checks"])
                self.assertEqual(r["state"]["gene"]["familiarity"]["mode"], arm)
                self.assertEqual(len(r["sample"]), 4)
                self.assertEqual(len(r["walk"]), 4)
