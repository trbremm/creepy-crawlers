"""Replay all four arms from cold processes and challenge the scorer itself."""
import json
import unittest

from .research_grade import grade, HERE
from .research_trial import run
from .research_rescue import complete


class Research(unittest.TestCase):
    def test_replay(self):
        actual = run()
        self.assertEqual(actual, json.loads((HERE/"trial_answers.json").read_text()))
        self.assertEqual(actual["lookup"], actual["taught"])
        report = complete(actual)
        self.assertEqual(report, json.loads((HERE/"trial_results.json").read_text()))
        for arm in report["summary"].values():
            self.assertEqual(arm["final_passes"], 18)

    def test_changed_catalog_rejected_before_trials(self):
        from unittest.mock import patch
        with patch("pandora.research_trial.gzip.decompress", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "Unexpected trial catalog"):
                run()

    def test_grade_rejects_bad_count_or_method(self):
        outputs = json.loads((HERE/"trial_answers.json").read_text())
        outputs["public"][0][1][-1] += 1
        outputs["public"][1][0] = "recover"
        rows, _ = grade(outputs)
        self.assertEqual([r["result"] for r in rows[:2]], ["wrong", "wrong"])
        outputs["public"].pop()
        with self.assertRaises(ValueError):
            grade(outputs)
