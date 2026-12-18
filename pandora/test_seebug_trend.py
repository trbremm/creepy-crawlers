import json
import unittest
from .seebug_trend import ROOT, PRIOR, reindex, start, worker, practice
from .seebug_recovery import dna


class Direction(unittest.TestCase):
    def test_clock_injection_rejected(self):
        gene = dna.learned(11, context="trend")
        gene["regulation_school"]["switch"] = 433
        with self.assertRaises(ValueError):
            dna.grow(gene)

    def test_identical_memory_opposite_direction(self):
        # A diagnostic history, never part of schooling or live grades.
        stream, cue = next(practice(33404, 1))
        k = "KM".index(cue)
        replies = []
        law = dict(gain=[0]*45, samples=[1]*45)
        for previous in ([1, 0, 0], [0, 0, 1]):
            state = start(11, law, "trend")
            state["law"]["recent"][k] = previous
            with worker(state) as c:
                reply = c(practice=stream, cue=cue)
                event = c(bit=1)
                replies.append((reply, event["size"], event["group"]))
                self.assertEqual(event["delta"], previous[-1]-previous[0])
        self.assertEqual(*replies)

    def test_exact_school(self):
        law = json.loads((ROOT/"law.json").read_bytes())
        self.assertEqual(reindex(law, "pooled"), json.loads((PRIOR/"release.json").read_bytes())["law"])
        self.assertEqual(reindex(reindex(law, "reverse"), "reverse"), law)
        with self.assertRaises(ValueError):
            reindex(dict(law, gain=[0]*44), "pooled")

    def test_signal_intervention(self):
        for folder, count in ((ROOT, 576), (ROOT/"transitions", 192)):
            law = json.loads((folder/"law.json").read_bytes())
            self.assertEqual(sum(law["samples"]), count)
            for name, arms in json.loads((folder/"comparison.json").read_bytes()).items():
                record = arms["trend"]
                self.assertEqual(len(record["walk"]), 4)
                self.assertEqual(sum(v[0] for v in record["directions"].values()), 2048-6)
                self.assertEqual(sum(v[2]+v[3] for v in record["directions"].values()), record["changes"])
                self.assertEqual(set(arms), {"fixed", "pooled", "trend", "reverse"})
                end = json.loads((folder/f"{name}.json").read_bytes())
                self.assertEqual(law["gain"], end["law"]["gain"])
                if "isolated" in record:
                    pair = record["isolated"]
                    self.assertEqual(pair["normal"]["size"], pair["reversed"]["size"])
                    self.assertNotEqual(pair["normal"]["active"], pair["reversed"]["active"])

    def test_learned_order_changes_choice(self):
        data = json.loads((ROOT/"transitions/comparison.json").read_bytes())
        weak = data["weak"]["trend"]
        example = weak["isolated"]
        self.assertEqual(example["index"], 6)
        self.assertLess(example["normal"]["delta"], 0)
        self.assertFalse(example["normal"]["active"])
        self.assertTrue(example["reversed"]["active"])
        self.assertEqual([x["active"] for x in weak["first"]], [True, False])
        self.assertGreater(weak["first"][0]["delta"], 0)
        self.assertLess(weak["first"][1]["delta"], 0)
        self.assertEqual(data["healthy"]["trend"]["caps"], 0)

    def test_cost_keeps_evidence_fixed(self):
        law = json.loads((ROOT/"transitions/law.json").read_bytes())
        for case in ("weak", "healthy", "reserved", "final"):
            pupil = json.loads((ROOT/f"price/{case}.json").read_bytes())
            self.assertEqual(pupil["law"]["gain"], law["gain"])
            self.assertEqual(pupil["law"]["samples"], law["samples"])
            spec = pupil["gene"]["regulation_school"]
            self.assertEqual(spec["cost"], 1)
            spec["cost"] = -1
            with self.assertRaises(ValueError):
                dna.grow(pupil["gene"])
