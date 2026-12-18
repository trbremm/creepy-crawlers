"""Force the selector to earn its choice from unlabeled partitions."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from . import questions as q
from . import transfer


class Questions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = q.clock()["survivors"]
        cls.probes = q.library(q.inventory())

    def test_partition_ranking(self):
        plan = q.choose(self.rules, self.probes)
        self.assertEqual(len(plan["scores"]), 18)
        best = {p.port:min(item["worst"] for item in plan["scores"] if item["port"] == p.port)
                for p in self.probes}
        self.assertEqual(best, {"component":1, "equal":2, "transition":3})
        self.assertEqual(plan, q.choose(self.rules[::-1], self.probes[::-1]))
        self.assertEqual(plan["selected"]["index"], 1)

    def test_only_bins_cross_worker_boundary(self):
        real = subprocess.check_output
        def inspect(cmd, **kwargs):
            payload = json.loads(kwargs["input"])
            self.assertTrue(all(type(b) is int and 0 <= b < 8
                                for probe in payload for model in probe for b in model))
            return real(cmd, **kwargs)
        with patch.object(q.subprocess, "check_output", side_effect=inspect), \
                patch("mendel.heading.axes", side_effect=AssertionError), \
                patch.object(q, "observe", side_effect=AssertionError):
            plan = q.preview(self.rules)
        self.assertEqual(plan["selected"]["port"], "component")

    def test_changed_outcome_same_first_question(self):
        # Each candidate could be the hidden truth. Observe only the selected cell.
        plans = []
        for hidden in self.rules:
            seen = []
            def evaluator(probe):
                seen.append(probe.record())
                return min(probe.readings(hidden))
            result = q.consult(self.rules, self.probes, evaluator)
            self.assertEqual(result["survivors"], [hidden])
            self.assertEqual(len(seen), 1)
            plans.append(result["steps"][0]["plan"])
        self.assertTrue(all(p == plans[0] for p in plans))

    def test_restrict_inputs_then_remove_studies(self):
        results = q.experiment()
        winner = results["full"]["survivors"]
        self.assertEqual(len(winner), 1)
        for key in ("heights_only","without_springs"):
            path = results[key]
            self.assertEqual(path["survivors"], winner)
            self.assertEqual([(s["plan"]["selected"]["port"],s["left"]) for s in path["steps"]],
                             [("equal",2),("transition",1)])
        self.assertEqual(results["writes_only"]["status"], "ambiguous")
        self.assertEqual(len(results["writes_only"]["survivors"]), 3)

    def test_no_informative_option_and_contradiction(self):
        probe = q.Probe("a", "component", 0, (1, 3, 5))
        self.assertIsNone(q.choose(self.rules, [probe])["selected"])
        self.assertIsNone(q.choose(self.rules, [])["selected"])
        with self.assertRaisesRegex(ValueError, "contradicts"):
            q.consult(self.rules, self.probes, lambda _: 910)

    def test_possible_scales_cannot_fake_a_split(self):
        # x and y differ, but a change of units could make both report 2.
        offer = q.Probe("a", "component", 0, (2, 4, 2))
        self.assertIsNone(q.choose([0,1],[offer])["selected"])

    def test_anonymous_studies_and_ignored_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"experiments").mkdir()
            paths = []
            for i, ((source, part), _) in enumerate(q.PORTS.items()):
                script = root/source
                script.parent.mkdir(parents=True, exist_ok=True)
                script.write_text("raise AssertionError()")
                key = str(100-i)
                path = root/"experiments"/(key+".json")
                path.write_text(json.dumps(dict(id=key, sources=[source], parts=[part])))
                paths.append(path)
            before = q.preview(self.rules, root)
            for path in paths:
                item = json.loads(path.read_text())
                item.update(claims=["fake"], result=-999, procedure="Never execute")
                path.write_text(json.dumps(item))
            self.assertEqual(before, q.preview(self.rules, root))
            self.assertEqual(before["selected"]["port"], "component")

    def test_no_manual_fallback_on_conflict(self):
        with patch.object(q,"observe",return_value=999), \
                patch("mendel.heading.axes", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "contradicts"):
                transfer.calibration()
