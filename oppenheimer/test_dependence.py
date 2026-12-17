import unittest

from .dependence import report, run, MEMBERS


def task(**changes):
    return dict(dict(member="Gauss", task="paired", gate="same error limit",
                     evidence="fixture", gpt="none", other_help="none",
                     runtime="local", result="pass", gpt_turns=0), **changes)


class Dependence(unittest.TestCase):
    def test_intake(self):
        from .dependence import DIRECTORY
        r = run(DIRECTORY / "2026-12-17-2130.json")
        self.assertEqual(set(r["members"]), set(MEMBERS))
        self.assertFalse(r["missing_members"])
        self.assertEqual(r["council"]["gpt_assisted"], 9)
        self.assertEqual(r["council"]["local_runtime"], 2)
        self.assertIsNone(r["council"]["total_gpt_turns"])
        self.assertIsNone(r["comparison"])

    def test_denominator(self):
        r = report([task(), task(task="failed", result="fail"),
                    task(task="open", result="pending", gpt="unknown", gpt_turns=None),
                    task(task="other", other_help="used", runtime="other_remote"),
                    task(task="codex", gpt="used", gpt_turns=2)])
        self.assertEqual(len(r["missing_members"]), 8)
        self.assertEqual(r["council"]["gpt_free_pass_pct"], 40)
        self.assertEqual(r["council"]["local_unassisted_passes"], 1)
        self.assertEqual(r["council"]["unknown_gpt"], 1)

    def test_changes(self):
        prior = [task(gpt="used", gpt_turns=4)]
        self.assertEqual(report([task()], prior)["comparison"]["gpt_free_pass_delta_pp"], 100)
        bad = report([task(result="fail")], prior)["comparison"]
        self.assertEqual(bad["lost_passes"], ["paired"])
        self.assertIsNone(bad["gpt_free_pass_delta_pp"])
        self.assertEqual(report([task(result="pending")], prior)["comparison"]["status"], "incomplete")
        for changed in (task(task="other"), task(gate="weaker"), task(member="Darwin")):
            self.assertEqual(report([changed], prior)["comparison"]["status"],
                             "different slate or quality gate")

    def test_invalid_records(self):
        for rows in ([], [task(), task()], [task(gpt_turns=True)], [task(runtime="gpt")],
                     [task(gpt_turns=None)], [task(evidence=" ")], [task(gpt="used")]):
            with self.assertRaises(ValueError):
                report(rows)
