import unittest
from pathlib import Path

from .dungeon_keep import Selective, read
from .dungeon_keep_check import calls, check, counterfactual, moved, split
from .dungeon_protect import trial

PILOT = Path(__file__).with_name("dungeon_keep_pilot")


class KeepTest(unittest.TestCase):
    def test_room_comparisons(self):
        for file in ("probe.jsonl", "lung.jsonl"):
            rows = calls(PILOT / file)
            self.assertEqual(len(rows), 6)
            for i in range(2):
                a, b, c = split(rows[i]["prompt"])
                x, y, z = split(rows[i + 3]["prompt"])
                self.assertEqual((a, c), (x, z))
                self.assertEqual(b == y, file == "probe.jsonl")
            if file == "lung.jsonl":
                self.assertEqual([r["answer"] for r in rows], list("413431"))

    def test_named_protection(self):
        saved = read(PILOT / "names.json")
        costs = iter(saved["sizes"])
        rows = iter(calls(PILOT / "names.jsonl"))

        def replay(prompt, grammar, limit):
            row = next(rows)
            self.assertEqual(
                (row["prompt"], row["grammar"], row["limit"]), (prompt, grammar, limit)
            )
            return row["answer"]

        result = trial(PILOT, replay, lambda _: next(costs))
        self.assertEqual(result["votes"], saved["votes"])
        self.assertEqual(result["result"], saved["result"])
        for vote in result["votes"]:
            self.assertIn(vote["keep"], vote["remaining"].splitlines())
        self.assertIsNone(next(rows, None))
        self.assertIsNone(next(costs, None))

    def test_journal(self):
        # With one line of space the reader may keep either record.
        for keep in ["old", "new"]:

            def choose(kind, prompt, n):
                self.assertEqual((kind, n), ("erase", 2))
                return "2" if "1 " + keep in prompt else "1"

            ring = Selective(dict(memory="old"), 3, len, choose)
            ring.push("new")
            self.assertEqual(ring.text(), keep)

    def test_live_journal(self):
        outcome = check(PILOT)
        self.assertEqual(outcome["budget"], 63)
        for step in outcome["history"]:
            self.assertLessEqual(step["costs"][-1], 63)
            self.assertTrue(all(cost > 63 for cost in step["costs"][:-1]))

    def test_controls(self):
        saved = read(PILOT / "control.json")
        rows = iter(calls(PILOT / "control.jsonl"))
        sizes = iter(saved["sizes"])

        def replay(prompt, n):
            row = next(rows)
            self.assertEqual((row["prompt"], row["n"]), (prompt, n))
            return row["answer"]

        result = counterfactual(PILOT, replay, lambda _: next(sizes))
        self.assertEqual(result, saved["result"])
        self.assertIsNone(next(sizes, None))
        choices = read(PILOT / "run.json")["decisions"]
        controls = moved(choices, read(PILOT / "reverse.json"), replay)
        self.assertEqual(controls, read(PILOT / "moved.json"))
        self.assertIsNone(next(rows, None))
