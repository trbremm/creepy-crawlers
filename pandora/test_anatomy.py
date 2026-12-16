"""Contracts for the living loop, optional specialists and the archive."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from . import anatomy, audit, needs
from .catalog import catalog
from .introspection import compare, shortlist
from .test_pandora import invoke


class Anatomy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = catalog()

    def test_inventory(self):
        registry = self.entries.registry
        self.assertEqual(set(anatomy.snapshot()), set(registry.cards))
        files = set()
        for row in anatomy.records(self.entries):
            self.assertTrue(row["available"], row)
            files.update(row["files"])
        for path in Path(__file__).parent.iterdir():
            if path.suffix in (".py", ".js", ".html", ".mjs", ".cjs") and not path.name.startswith(
                ("test_", "check_")
            ):
                self.assertIn("pandora/" + path.name, files)
        for op, owner in (
            ("pandora.grow", "creature"),
            ("pandora.it", "it"),
            ("pandora/reflection.py", "mirror"),
        ):
            self.assertEqual(registry.record(op)["development"]["id"], owner)

    def test_commands(self):
        for command, area in (("organs", "living"), ("shelf", "shelf"), ("laboratory", "library")):
            result = invoke(command, "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)
            self.assertEqual(rows[0]["area"], area)
        self.assertNotEqual(invoke("shelf", "Singularity").returncode, 0)
        self.assertIn(b"Freud", invoke("shelf", "freud").stdout)
        self.assertEqual(
            json.loads(invoke("audit", "einstein", "--json").stdout)[0]["id"], "einstein"
        )

    def test_repeat(self):
        results = audit.run(self.entries, audit.TESTS)
        for key, row in results.items():
            self.assertTrue(row.get("restored"), (key, row))
        self.assertEqual(
            results["freud"]["runs"]["present"]["action"],
            results["freud"]["runs"]["disconnected"]["action"],
        )
        self.assertEqual(results["steampunk"]["changed"], False)
        self.assertEqual(results["learn"]["verdict"], "beneficial")
        self.assertEqual(results["synthesis"]["runs"]["present"], 11)

    def test_library_excluded(self):
        for research in (False, True):
            rows = shortlist(
                self.entries,
                "Pascal archive",
                "selective evidence archive",
                [],
                experimental=research,
            )
            self.assertEqual(any(r["name"] == "spawn/pascal_archive.py" for r in rows), research)
        rows = shortlist(self.entries, "Construct a function from examples", "function", [])
        self.assertIn("pandora/synthesis.py", [r["name"] for r in rows])
        self.assertTrue(all(r["contract"] != "script" for r in rows))
        self.assertFalse(any("test_" in r["name"] for r in rows))

    def test_reversed_menu(self):
        inputs = {"need": "look up an ability", "evidence": "missing"}
        menu = [{"name": "a", "contract": "first"}, {"name": "b", "contract": "second"}]

        def first(*args):
            return '{"candidate":1,"reason":"first only"}'

        def follow(system, prompt, limit):
            i = next(i for i, v in json.loads(prompt)["candidates"].items() if v["name"] == "b")
            return json.dumps({"candidate": int(i), "reason": "second skill"})

        with patch("pandora.introspection.shortlist", return_value=menu):
            self.assertIsNone(
                compare(None, "test", inputs, [], first, check_order=True)["candidate"]
            )
            self.assertEqual(
                compare(None, "test", inputs, [], follow, check_order=True)["candidate"]["name"],
                "b",
            )

    def test_recommendation_is_only_a_record(self):
        with needs.database(Path(":memory:")) as db:
            obs = {"operation": "example", "goal": "Prepare a review", "measurements": {}}
            k = needs.remember(db, obs)
            proof = {
                "component": "ego",
                "goal": obs["goal"],
                **{
                    k: "fixture-" + k
                    for k in ("fresh", "simpler", "integrated", "disconnected", "restored")
                },
            }
            with self.assertRaises(ValueError):
                needs.recommend(db, self.entries, k, "ego", proof)
            for i in range(2):
                if i:
                    needs.remember(db, obs)
                seq = needs.history(db, k)[-1]["seq"]
                with db:
                    needs.event(
                        db,
                        k,
                        "reflection",
                        {"attempt": seq, "comparison": {"candidate": {"name": "pandora.ego"}}},
                    )
            with db:
                db.execute("UPDATE needs SET state='resolved' WHERE id=?", (k,))
            needs.recommend(db, self.entries, k, "ego", proof)
            self.assertEqual(needs.report(db, k)[0]["promotion"], "ego")
            self.assertEqual(self.entries.registry.cards["ego"]["area"], "shelf")
