import unittest

from .dependence import report, run, roster_for, MEMBERS, FOUNDING_MEMBERS, DIRECTORY


def task(**changes):
    return dict(dict(member="Gauss", task="paired", gate="same error limit",
                     evidence="fixture", gpt="none", other_help="none",
                     runtime="local", result="pass", gpt_turns=0), **changes)


class Dependence(unittest.TestCase):
    def test_intake(self):
        r = run(DIRECTORY / "2026-12-17-2130.json")
        self.assertEqual(set(r["members"]), set(FOUNDING_MEMBERS))
        self.assertFalse(r["missing_members"])
        self.assertEqual(r["council"]["gpt_assisted"], 9)
        self.assertEqual(r["council"]["local_runtime"], 2)
        self.assertIsNone(r["council"]["total_gpt_turns"])
        self.assertIsNone(r["comparison"])

    def test_roster_change(self):
        old = DIRECTORY / "2026-12-17-2150.json"
        self.assertEqual(len(run(old)["members"]), 9)
        self.assertEqual(len(MEMBERS), 13)
        self.assertNotIn("Historian", roster_for("2026-12-18-1421.json"))
        self.assertIn("Historian", roster_for("2026-12-18-2059.json"))
        self.assertIn("Thiago", MEMBERS)
        self.assertNotIn("Thiago", run(DIRECTORY / "2026-12-17-2353.json")["members"])
        self.assertIn("Thiago", run(DIRECTORY / "2026-12-18-0909.json")["members"])
        r = run(DIRECTORY / "2026-12-17-2154.json", old)
        self.assertIn("BrownianMotion", r["members"])
        self.assertEqual(r["comparison"]["status"], "different slate or quality gate")
        with self.assertRaises(ValueError):
            report([task(member="BrownianMotion")], roster=FOUNDING_MEMBERS)

    def test_toddler_intake(self):
        prior = DIRECTORY / "2026-12-17-2353.json"
        self.assertEqual(len(run(prior)["members"]), 10)
        # Genesis sleep was recorded on a separate branch before this intake.
        with self.assertRaises(ValueError):
            report([task(member="Toddler")], roster=roster_for("2026-12-18-0324.json"))
        row = run(DIRECTORY / "2026-12-18-0830.json", prior)
        self.assertNotIn("Thiago", row["members"])
        self.assertEqual(row["members"]["Toddler"]["assignments"], 1)
        self.assertEqual(row["comparison"]["status"], "different slate or quality gate")

    def test_denominator(self):
        r = report([task(), task(task="failed", result="fail"),
                    task(task="open", result="pending", gpt="unknown", gpt_turns=None),
                    task(task="other", other_help="used", runtime="other_remote"),
                    task(task="codex", gpt="used", gpt_turns=2)])
        self.assertEqual(len(r["missing_members"]), len(MEMBERS)-1)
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
