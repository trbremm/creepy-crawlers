import unittest

from .pascal_director import decide, run


class PascalDirectorTest(unittest.TestCase):
    def test_decisions(self):
        for early, late, full, phrase in [
            (.02, .10, .001, "early half"),
            (.10, .02, .001, "late half"),
            (.05, .055, .001, "four equal"),
            (.25, .30, .001, "interactions"),
            (.02, .10, .04, "reference"),
        ]:
            with self.subTest(phrase=phrase):
                errors = dict(none=.2, early=early, late=late, all=full)
                self.assertIn(phrase, decide(errors))

    def test_replay_and_common_prefixes(self):
        result = run()
        arms = result["arms"]
        self.assertEqual(arms["none"][:8], arms["late"][:8])
        self.assertEqual(arms["early"][:8], arms["all"][:8])
        self.assertGreater(arms["early"][-1]["error"], arms["none"][-1]["error"])
        self.assertIn("late half", result["next_test"])
