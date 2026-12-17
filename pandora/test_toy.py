"""Run from the root with python -m unittest pandora.test_toy."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from pandora import toy


class Pipeline(unittest.TestCase):
    def test_committed_example(self):
        for path, content in toy.generate(toy.ROOT / "chorus-pack").items():
            self.assertEqual(toy.read(path), content, str(path))

    def test_new_recipe_and_source_drift(self):
        with tempfile.TemporaryDirectory(dir=toy.ROOT) as temp:
            folder = Path(temp)
            example = toy.ROOT / "chorus-pack"
            recipe = json.loads(toy.read(example / "toy.json"))
            recipe.update(slug="second-test", title="<test>")
            (folder / "toy.json").write_text(json.dumps(recipe))
            (folder / "toy.js").write_text("// renderer")
            (folder / "README.md").write_text("Notes")
            data = folder / "pack.json"
            data.write_text('["</script>"]')
            files = toy.generate(folder)
            html = toy.DOCS / "second-test/index.html"
            self.assertIn("&lt;test&gt;", files[html])
            self.assertIn(r"\u003c/script>", files[html])
            journal = files[toy.DOCS / "journal/index.html"]
            self.assertLess(journal.index("<!-- /toy second-test -->"), journal.index("<!-- toy stream-memory -->"))
            data.write_text("[1]")
            self.assertNotEqual(files[html], toy.generate(folder)[html])
            recipe["slug"] = "volume"
            (folder / "toy.json").write_text(json.dumps(recipe))
            with self.assertRaisesRegex(ValueError, "already exists"):
                toy.generate(folder)

    def test_advice_only(self):
        with patch("pandora.hive.consult", return_value="draft") as ask:
            self.assertEqual(toy.advise(toy.ROOT / "chorus-pack"), "draft")
            self.assertIn("How many streams", ask.call_args.args[1])

    def test_validation(self):
        for value in ("../escape", "", "two words"):
            with self.assertRaises(ValueError):
                toy.slug(value)
        with self.assertRaises(ValueError):
            toy.controls([dict(id="delay", label="Delay", min=1, initial=3, max=2)])
