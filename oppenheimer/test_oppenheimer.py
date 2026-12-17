import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .memory import remember, consolidate
from .recall import HOME, BASE, read, genome, rank
from .replay import replay


class Oppenheimer(unittest.TestCase):
    def test_isolation(self):
        spec, boards = genome()
        self.assertIn("reviewer", boards)
        with TemporaryDirectory() as tmp:
            candidate = Path(tmp) / "candidate.json"
            for bad in [dict(spec, permissions="push"), dict(spec, budget=0),
                        dict(spec, roles={"reader": "../play"})]:
                candidate.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    genome(candidate)

    def test_address_swap(self):
        records = {"one": "a\nred", "two": "b\nblue"}
        spec, _ = genome()
        red = rank(records, "red", spec)
        self.assertEqual(red[0]["source"], "one")
        self.assertEqual(rank(records, "blue", spec)[0]["source"], "two")
        self.assertEqual(rank(records, "red", spec, "shuffled", 1)[0]["source"], "two")
        self.assertEqual(rank(records, "absent", spec), [])

    def test_disagreement(self):
        card = json.loads(read(next((HOME / "memory").glob("*.json"))))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            remember(dict(card, outcome="supports"), folder)
            with self.assertRaises(FileExistsError):
                remember(card, folder)
            with self.assertRaises(ValueError):
                remember(dict(card, source="../private"), folder)
            (folder / "second.json").write_text(json.dumps(dict(card, outcome="challenges")))
            group, = consolidate(folder)
            self.assertIn("conflict", group["flags"])
            self.assertIn("repeated source", group["flags"])
            self.assertEqual(group["distinct_blobs"], 1)

    def test_snapshot(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "packets"
            actual = replay(genome()[0], export=folder)
            self.assertEqual(actual, json.loads(read(HOME / "result.json")))
            for i, trial in enumerate(actual["trials"], 1):
                for packet in folder.glob(f"{i}-*.json"):
                    data = json.loads(read(packet))
                    self.assertNotIn("expected", data)
                    self.assertLessEqual(len(data["records"]), actual["budget"])
                    for name in data["records"]:
                        self.assertLess(Path(name).name[:4], trial["task"][:4])
