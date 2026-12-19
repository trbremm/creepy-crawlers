"""A comparison route carries a question, never a new verification."""
from copy import deepcopy
import unittest

from .relations import ROOT, load, pulse
from .routes import routes
from .test_relations import group, body


class RouteTests(unittest.TestCase):
    def test_only_verified_endpoints_and_stable_ties(self):
        layout = body(group("z", "a", "m"), group("a", "b", "m"),
                      group("first", "m", "u"))
        status = dict(a="verified", b="verified", m="manual", u="unmapped")
        before = deepcopy(status)
        expected = {"u": [("first", "m"), ("z", "a")]}
        self.assertEqual(routes(layout, status), expected)
        layout["groups"].reverse()
        self.assertEqual(routes(layout, status), expected)
        self.assertEqual(status, before)
        layout["groups"].append(group("short", "u", "b"))
        self.assertEqual(routes(layout, status), {"u": [("short", "b")]})

    def test_do_not_bridge_missing_evidence(self):
        layout = body(group("one", "a", "b"), group("two", "c", "d"))
        status = dict(a="manual", b="unmapped", c="manual", d="unmapped")
        with self.assertRaisesRegex(ValueError, "No verified"):
            routes(layout, status)
        with self.assertRaisesRegex(ValueError, "Missing comparison"):
            routes(layout, dict(status, a="verified"))

    def test_selective_readers_survive_loss_of_shared_question(self):
        layout = load(ROOT / "argiope/research-body.json")
        old = {"which-touch", "meaningful-repeat", "quiet-twin"}
        added = {"move-the-address", "ignore-repeat"}
        for start, target in [("seam-select", "seam-meaning"),
                              ("seam-meaning-query", "eraser-events")]:
            for names in (old, old | added):
                fragment = dict(layout, groups=[g for g in layout["groups"] if g["id"] in names])
                reached = pulse(fragment, start, "which-touch")
                if names == old:
                    self.assertEqual(reached, {start})
                else:
                    self.assertIn(target, reached)
                    self.assertIn(start, pulse(fragment, target, "which-touch"))
