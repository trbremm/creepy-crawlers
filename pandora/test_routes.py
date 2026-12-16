"""The route table is the only list of grow routes."""
import unittest
from pathlib import Path

from .anatomy import inventory
from .routes import FRANKENBOLT, LAB, ROUTES, accepts, files, module

ROOT = Path(__file__).resolve().parents[1]
# voice_port stages a checkpoint transition; activate() checks its receipt, not verify().
NO_REPLAY = {"voice_port"}


class Routes(unittest.TestCase):
    def test_modules_exist(self):
        for name in ROUTES:
            source = (ROOT / "pandora" / (module(name) + ".py")).read_text(encoding="utf-8")
            self.assertIn("def grow(", source, name)
            if name not in NO_REPLAY:
                self.assertIn("def verify(", source, name)

    def test_kinds(self):
        self.assertTrue(accepts("designer_fair", LAB))
        self.assertTrue(accepts("talk_air", FRANKENBOLT))
        self.assertFalse(accepts("talk_air", LAB))
        self.assertTrue(accepts("designer", LAB))
        self.assertTrue(accepts("designer", FRANKENBOLT))
        self.assertTrue(accepts("shadow", FRANKENBOLT))
        self.assertFalse(accepts("shadow", LAB))
        self.assertFalse(accepts("unknown", FRANKENBOLT))
        self.assertEqual(module("lobes"), "inertial_lobes")
        self.assertEqual(module("lobes", reference=True), "lobes")

    def test_anatomy_owns_every_route(self):
        owned = {p for row in inventory().values() for p in row["files"]}
        for paths in files(ROOT).values():
            self.assertLessEqual(set(paths), owned)


if __name__ == "__main__":
    unittest.main()
