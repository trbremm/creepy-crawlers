"""Run with python -m unittest pandora.test_toy_views."""
from pathlib import Path
import json
import unittest

from docs.tools import site
from pandora.toy_views import plan


class ViewPlan(unittest.TestCase):
    def test_build_uses_pandora(self):
        registry = site.load()
        views = plan(registry)
        generated = site.built_pages_js(registry).split("window.CC_PAGES = ", 1)[1]
        self.assertEqual(json.loads(generated.strip().rstrip(";"))["views"], views)
        routes = views["routes"]
        self.assertEqual(routes["joint/"]["bodies"], ["fish"])
        self.assertEqual(routes["bodygen/"]["bodies"], ["fish", "pillbug"])
        self.assertEqual(routes["godot-fly/"]["via"], "godot")
        self.assertNotIn("godot-fly/game.html", routes)
        self.assertNotIn("journal/", routes)
        for page in registry["pages"]:
            if page["rank"] == "skip":
                continue
            path = Path(site.DOCS) / page["path"]
            if path.is_dir():
                path /= "index.html"
            if "<canvas" in path.read_text(encoding="utf-8").lower():
                self.assertIn(page["path"], routes)

    def test_recipe_can_be_planned_before_html_exists(self):
        pending = {"path": "fresh-recipe-test/", "rank": "card", "recipe": "example/toy.json"}
        self.assertEqual(plan({"pages": [pending]})["routes"], {"fresh-recipe-test/": {"via": "kit"}})

    def test_unregistered_source_does_not_gain_a_body(self):
        routes = plan(site.load())["routes"]
        for path in ["fly/", "biped/", "antennae/"]:
            self.assertNotIn("bodies", routes[path])
