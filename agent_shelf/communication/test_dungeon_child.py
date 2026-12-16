"""Check the frozen split and replay all three parties without a model server."""

import json
import unittest

from .dungeon_child import HANDOFF, HERE, Ring, check_ring, parent, read, verify_return
from .growth import WINDOW

PILOT = HERE / "dungeon_child_pilot"


class ChildTest(unittest.TestCase):
    def test_fifo(self):
        ring = Ring(5, len)
        for s in ["a", "b", "c", "d"]:
            ring.push(s)
        self.assertEqual(ring.text(), "b\nc\nd")
        ring.push("123456")
        self.assertEqual(ring.text(), "")
        ring.push("next")
        self.assertEqual(ring.text(), "next")

    def test_branch(self):
        pending, source, fen = parent()
        note = read(PILOT / "handoff.json")
        self.assertEqual(note["model"], source["model"])
        self.assertEqual(note["restored"], fen["tokens"])
        self.assertEqual(
            note["prompt"], fen["prompt"].split("\nNew descent. Recent events:")[0] + "\n" + HANDOFF
        )
        self.assertIn(source["memory"], note["prompt"])
        self.assertEqual(note["note"], ("We" + note["completion"]["text"]).strip())
        self.assertLessEqual(note["limit"] + note["tokens"], WINDOW)
        self.assertGreater(note["completion"]["timings"]["cache_n"], 0)
        for name in ("child", "blank", "ring"):
            folder = PILOT / name
            if name == "ring":
                ring = read(folder / "ring.json")
                self.assertEqual(ring["budget"], note["note_tokens"])
                # Token counts measured and independently replayed by the live tokenizer.
                costs = iter(k for entry in ring["trace"] for k in entry["costs"])
                result = check_ring(folder, source, lambda _: next(costs))
                self.assertIsNone(next(costs, None))
                memory = read(folder / "setup.json")["memory"]
            else:
                memory = note["note"] if name == "child" else ""
                result = verify_return(folder, dict(source, memory=memory))
            self.assertEqual(result["initial"], pending["party"])
            rows = [json.loads(s) for s in (folder / "calls.jsonl").read_text().splitlines()]
            self.assertEqual(rows[0]["answer"], fen["answer"])
            self.assertEqual(
                rows[1]["prompt"], pending["prompt"].replace(source["memory"], memory, 1)
            )
            self.assertEqual([r["replayed"] for r in rows], [True] + [False] * (len(rows) - 1))
            self.assertEqual(rows[1]["cache"], 0)
            self.assertTrue(all(r["tokens"] + 1 <= WINDOW for r in rows))
