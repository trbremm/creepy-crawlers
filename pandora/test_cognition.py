import json
import os
from pathlib import Path
import tempfile
import unittest

from . import cognition as core
from . import self_study as lab


class Cognition(unittest.TestCase):
    def test_selects_and_stops(self):
        with core.hive() as ask:
            seen = []
            def measure(mask):
                seen.append(mask)
                return not (mask & 6)
            study = core.learn(["one", "two", "three"], measure, ask)
            self.assertEqual(study["status"], "resolved")
            self.assertEqual(len(seen), 4)
            self.assertEqual(study["forecast"], [not i & 6 for i in range(8)])
            no_data = core.learn(["x"], measure, ask, budget=0)
            self.assertEqual(no_data["forecast"], [None, None])
            off = core.learn(["x"], lambda _: False, ask)
            self.assertEqual(core.challenge(off, measure)["rule"], [0])
            self.assertIsNone(core.undo([0], 1))

    def test_joint_and_counterexample(self):
        with core.hive() as ask:
            def fixture(m):
                return m != 3
            first = core.learn(["a", "b"], fixture, ask)
            self.assertEqual(first["forecast"], [True]*4)
            self.assertEqual(core.challenge(first, fixture)["rule"], [3])
            # This target violates monotonicity. A transfer sweep must expose it.
            def restoring(m):
                return m in (0, 3)
            initial = core.learn(["a", "b"], restoring, ask)
            frozen = core.challenge(initial, restoring)
            self.assertEqual(core.grade(frozen["forecast"], [True, False, False, True])["errors"], [3])
            self.assertIsNone(core.compress(frozen["history"]+[dict(input=3, observed=True)]))

    def test_invalid_supply(self):
        with core.hive() as ask:
            with self.assertRaises(ValueError):
                core.learn(["a"], lambda _: None, ask)
            with self.assertRaises(ValueError):
                core.learn(["a"]*6, bool, ask)

    def test_real_ports(self):
        old = os.environ.get("PANDORA_NEEDS_DB")
        with tempfile.TemporaryDirectory() as home:
            folder = Path(home)/"run"
            result = lab.run(folder)
            self.assertEqual(os.environ.get("PANDORA_NEEDS_DB"), old)
            self.assertEqual(result["analogy"]["scores"]["first"]["correct"], 11)
            self.assertEqual(result["analogy"]["scores"]["relearned"]["correct"], 32)
            with self.assertRaises(FileExistsError):
                lab.run(folder)
            with self.assertRaises(ValueError):
                lab.try_case(folder, "unknown", 1)
            saved = json.loads((folder/"study.json").read_bytes())
            self.assertEqual(saved["studies"]["redundant"]["rule"], [])
            self.assertEqual(sum(len(s["repairs"]) for s in result.values()), 75)
