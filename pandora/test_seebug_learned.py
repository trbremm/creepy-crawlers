import json
import unittest
from .bug_consequence import LAB
from .seebug_learned import pupil, dna, school, practice, train, CASES

HERE = LAB.parent / "seebug-learned"


class LearnRegulation(unittest.TestCase):
    def test_paired_school(self):
        law = school(4)["law"]
        self.assertEqual(sum(law["samples"]), 4)
        self.assertTrue(all(abs(v) <= 24*n for v, n in zip(law["gain"], law["samples"])))
        self.assertEqual(law["recent"], [[], []])

    def test_no_inherited_policy(self):
        gene = dna.learned(29)
        gene["regulation_school"]["gain"] = [1]*5
        with self.assertRaises(ValueError):
            dna.grow(gene)

    def test_exchange(self):
        rows = list(practice(3329, 20))
        law = dict(gain=[1]*5, samples=[1]*5, recent=[[], []], active=[False]*2)
        for arm in ("learned", "blank", "exchange"):
            frozen = pupil(11, law, arm)
            after, _, mask, _ = train(frozen, rows)
            self.assertEqual(any(mask), arm == "learned")
            self.assertFalse(any(mask[:3]))
            self.assertEqual(after["law"]["gain"], frozen.get("law", {"gain": [0]*5})["gain"])

    def test_transfer(self):
        data = json.loads((HERE/"comparison.json").read_bytes())
        law = json.loads((HERE/"school.json").read_bytes())["law"]
        self.assertEqual(sum(law["samples"]), 384)
        for name, (seed, _, _) in CASES.items():
            state = json.loads((HERE/f"{name}.json").read_bytes())
            self.assertNotEqual(seed, 47)
            self.assertEqual(state["law"]["gain"], law["gain"])
            self.assertFalse(state["gene"]["regulation_school"]["school"])
            self.assertEqual(data[name]["blank"]["caps"], 0)
            self.assertEqual(len(data[name]["learned"]["walk"]), 4)

    def test_context_ablation(self):
        schools = json.loads((HERE/"context/schools.json").read_bytes())
        original = json.loads((HERE/"school.json").read_bytes())["law"]
        for variant in ("size", "confidence"):
            law = schools[variant]["law"]
            self.assertEqual(len(law["samples"]), 15)
            self.assertEqual(sum(law["samples"]), 384)
            self.assertEqual(sum(law["gain"]), sum(original["gain"]))
            self.assertEqual(law["recent"], [[], []])
        data = json.loads((HERE/"context/comparison.json").read_bytes())
        for name, arms in data.items():
            for kind in ("size", "confidence"):
                self.assertEqual(len(arms[kind]["walk"]), 4)
            end = json.loads((HERE/f"context/{name}.json").read_bytes())
            self.assertEqual(end["law"]["gain"], schools["confidence"]["law"]["gain"])

    def test_release_evidence(self):
        record = json.loads((HERE/"context/release.json").read_bytes())
        prior = json.loads((HERE/"context/schools.json").read_bytes())["confidence"]["law"]
        self.assertEqual(sum(record["law"]["samples"]), 576)
        self.assertEqual(record["law"]["gain"][10:], prior["gain"][10:])
        for name, state in record["states"].items():
            self.assertEqual(state["law"]["gain"], record["law"]["gain"])
            self.assertFalse(state["gene"]["regulation_school"]["school"])
        self.assertEqual(record["cases"]["final"]["blank"]["caps"], 0)

    def test_sustained_pairs(self):
        before, after = [json.loads((HERE/f"context/{name}.json").read_bytes())
                         for name in ("release", "sustained")]
        self.assertEqual(before["law"]["samples"], after["law"]["samples"])
        self.assertEqual(before["law"]["gain"][10:], after["law"]["gain"][10:])
        self.assertNotEqual(before["law"]["gain"][:10], after["law"]["gain"][:10])
        self.assertEqual(after["cases"]["test"]["blank"]["caps"], 0)
        self.assertEqual(after["states"]["test"]["gene"], before["states"]["weak"]["gene"])
        self.assertEqual(after["states"]["test"]["law"]["gain"], after["law"]["gain"])
