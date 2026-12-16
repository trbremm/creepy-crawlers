import json
import unittest
from pathlib import Path

from .dungeon import Archive, Room
from .dungeon_replay import verify
from .dungeon_return import Return, history, inherited, verify_boundary, verify_return


class DungeonTest(unittest.TestCase):
    def test_saturation(self):
        root = Path(__file__).parent
        previous = [root / f"dungeon_return_{name}" for name in ("pilot", "02", "03")]
        pending = verify_boundary(root / "dungeon_return_04", previous)
        self.assertIn("You are Mira.", pending["prompt"].split("<|im_start|>user")[-1])
        self.assertEqual(pending["tokens"] + pending["reply_tokens"] - pending["window"], 43)
        self.assertEqual([hero["level"] for hero in pending["party"]], [9, 9, 9])

    def test_second_return(self):
        source = inherited([Path(__file__).with_name("dungeon_return_pilot")])
        folder = Path(__file__).with_name("dungeon_return_02")
        result = verify_return(folder, source)
        self.assertEqual(result["initial"], [dict(h, hp=12) for h in source["party"]])
        self.assertEqual(source["memory"].count("Recovered Dawn seal"), 2)
        rows = (folder / "calls.jsonl").read_text().splitlines()
        restored = json.loads((folder / "restore.json").read_text())["tokens"]
        reused = json.loads(rows[0])["cache"]
        self.assertTrue(0 < reused <= restored)
        for before, after in zip(result["initial"], result["party"], strict=True):
            self.assertEqual(after["xp"], before["xp"] + len(result["bag"]))
            self.assertEqual(after["upgrades"][:4], before["upgrades"])

    def test_retained_context(self):
        source = history()
        seen = []

        def act(prompt, n):
            seen.append(prompt)
            return "1"

        game = Return(act, source)
        game.sheets()
        self.assertEqual(game.initial, [dict(h, hp=12) for h in source["party"]])
        self.assertFalse(game.bag)
        game.promote()
        self.assertEqual(game.initial, [dict(h, hp=12) for h in source["party"]])
        self.assertEqual(len(seen), 3)
        for prompt in seen:
            self.assertIn("The party retreats before the flood", prompt)
            self.assertIn("Recovered Dawn seal", prompt)

    def test_return_transcript(self):
        result = verify_return(Path(__file__).with_name("dungeon_return_pilot"))
        for before, after in zip(result["initial"], result["party"], strict=True):
            self.assertEqual(after["xp"], before["xp"] + len(result["bag"]))
            self.assertEqual(after["upgrades"][:2], before["upgrades"])

    def test_loss(self):
        # Even with salves, the same low-power choice at every turn can lose.
        a = Archive(lambda p, n: "1")
        self.assertFalse(a.cross(Room("Deep water", 2, 999, 6, "salve")))
        self.assertEqual(a.rounds, 2)
        self.assertFalse(a.bag)
        self.assertEqual(a.party[0].xp, 0)

    def test_flood(self):
        a = Archive(lambda p, n: "1")
        self.assertFalse(a.cross(Room("Deep water", 2, 999, 0, "salve")))
        self.assertEqual(a.rounds, 18)

    def test_harmony(self):
        choices = iter("123")
        a = Archive(lambda p, n: next(choices))
        self.assertTrue(a.cross(Room("Gate", 2, 12, 1, "prism")))
        self.assertEqual(a.rounds, 1)
        self.assertEqual(a.bag, ["prism"])
        self.assertEqual([h.xp for h in a.party], [1, 1, 1])

    def test_sharing_and_vote(self):
        prompts = []
        choices = iter("212")

        def vote(prompt, n):
            prompts.append(prompt)
            return next(choices)

        a = Archive(vote)
        self.assertEqual(
            a.fork(1, [Room("A", 0, 10, 1, "salve"), Room("B", 1, 10, 1, "prism")]).name, "B"
        )
        self.assertTrue(prompts[1].startswith(prompts[0] + "2<|im_end|>"))
        self.assertTrue(prompts[2].startswith(prompts[1] + "1<|im_end|>"))

    def test_checkpoint(self):
        first = Path(__file__).with_name("dungeon_first")
        failed = verify(first)
        self.assertFalse(failed["won"])
        self.assertEqual(failed["party"][0]["hp"], 0)
        self.assertIn("Resistance left 7.", failed["events"][-2])
        prefix = (first / "calls.jsonl").read_text().splitlines()[:42]
        self.assertEqual(
            prefix, (first.parent / "dungeon_pilot/calls.jsonl").read_text().splitlines()[:42]
        )

    def test_expedition(self):
        result = verify(Path(__file__).with_name("dungeon_pilot"))
        self.assertTrue(result["won"])
        self.assertEqual(
            [s for s in result["bag"] if s.endswith(" seal")],
            ["Tide seal", "Stone seal", "Dawn seal"],
        )
        for h in result["party"]:
            self.assertEqual(
                (h["level"], h["xp"], len(h["upgrades"]), sum(h["arts"])), (3, 6, 2, 13)
            )
            self.assertGreater(h["hp"], 0)
