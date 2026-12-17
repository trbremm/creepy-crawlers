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


class Genome(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=toy.ROOT)
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        (self.folder / "README.md").write_text("# How far?\n")
        self.table = self.folder / "observations.json"
        self.table.write_text(json.dumps([
            {"group": "alpha", "time": 1, "read": {"distance": -2}},
            {"group": "alpha", "time": 2, "read": {"distance": 5}},
            {"group": "beta", "time": 1, "read": {"distance": 7}},
        ]))

    def test_from_scratch_and_replay(self):
        with patch("pandora.hive.consult", return_value="0 beads") as ask:
            files = toy.generate(self.folder, grow=True)
            ask.assert_called_once()
        path = self.folder / "toy.genome.json"
        genes = json.loads(files[path])
        self.assertEqual(genes["first"], "read.distance")
        self.assertEqual(genes["axis"], "time")
        self.assertIn('let mark = "beads"', files[self.folder / "toy.js"])
        html = files[toy.DOCS / genes["slug"] / "index.html"]
        self.assertIn('"values":[7]},null]', html)
        self.assertIn("data-recorded", html)
        path.write_text(files[path], encoding="utf8")
        with patch("pandora.hive.consult", side_effect=AssertionError):
            self.assertEqual(files, toy.generate(self.folder))
        genes["mark"] = "run arbitrary code"
        path.write_text(json.dumps(genes))
        with self.assertRaisesRegex(ValueError, "Unknown display"):
            toy.generate(self.folder)
        path.write_text(files[path], encoding="utf8")
        self.table.write_text("[]")
        with self.assertRaisesRegex(ValueError, "Research changed"):
            toy.generate(self.folder)

    def test_no_guessing_or_overwriting(self):
        with patch("pandora.hive.consult", return_value="unrecognized"):
            with self.assertRaisesRegex(ValueError, "outside"):
                toy.generate(self.folder, grow=True)
        self.assertFalse((self.folder / "toy.genome.json").exists())
        (self.folder / "another.json").write_text(self.table.read_text())
        with self.assertRaisesRegex(ValueError, "Choose one"):
            toy.generate(self.folder, grow=True)
        with patch("pandora.hive.consult", return_value="0 stems"):
            toy.generate(self.folder, grow=True, source=self.table.name)
        (self.folder / "toy.js").write_text("handmade")
        with self.assertRaisesRegex(ValueError, "hand-authored"):
            toy.generate(self.folder, grow=True)

    def test_real_genome(self):
        files = toy.generate(toy.ROOT / "chorus-levels")
        self.assertEqual(len(files), 9)
        for path, content in files.items():
            self.assertEqual(toy.read(path), content, str(path))


class LiveGenome(unittest.TestCase):
    def setUp(self):
        self.example = toy.ROOT / "chorus-criticality"
        self.inputs = {k: toy.read(self.example / k) for k in ("README.md", "request.json", "best.json")}

    def test_offline_rebuild(self):
        with patch("pandora.hive.consult", side_effect=AssertionError):
            files = toy.generate(self.example)
        self.assertEqual(len(files), 9)
        for path, content in files.items():
            self.assertEqual(toy.read(path), content, str(path))

    def test_fresh_live_folder(self):
        with tempfile.TemporaryDirectory(dir=toy.ROOT) as temp:
            folder = Path(temp)
            for k, v in self.inputs.items():
                (folder / k).write_text(v, encoding="utf8")
            # A different seed and size must reach the actual grown board.
            request = json.loads(self.inputs["request.json"])
            request["card"].update(seed=71, points=120)
            (folder / "request.json").write_text(json.dumps(request))
            with patch("pandora.hive.consult", return_value="moving facets") as ask:
                files = toy.generate(folder, grow=True, live=True)
                ask.assert_called_once()
            genes = json.loads(files[folder / "toy.genome.json"])
            html = files[toy.DOCS / genes["slug"] / "index.html"]
            data = json.loads(html.split('id="research">')[1].split('</script>')[0])["data"]
            self.assertEqual(data["genome"], genes)
            self.assertEqual(data["board"]["card"]["seed"], 71)
            self.assertEqual(len(data["board"]["idx"]), 120 * 12)
            self.assertEqual(data["board"]["card"]["spread"], json.loads(self.inputs["best.json"])["moving"]["spread"])
            self.assertIn("bodygen/davinci.js", html)
            self.assertNotIn("data-recorded", html)
            self.assertNotIn(request["request"], html)

    def test_live_validation(self):
        from mendel import live_toy
        genes = json.loads(toy.read(self.example / "toy.genome.json"))
        for changes in (dict(arm="eigen"), dict(style="other"), dict(window=0), dict(threshold=-1)):
            with self.assertRaises(ValueError):
                live_toy.express(dict(genes, **changes), self.inputs)
        with self.assertRaisesRegex(ValueError, "changed"):
            live_toy.express(genes, {**self.inputs, "best.json": "{}"})
        with self.assertRaisesRegex(ValueError, "outside"):
            live_toy.select(self.inputs, lambda *args, **kw: "untrusted response")
        with self.assertRaisesRegex(ValueError, "recorded lab"):
            toy.generate(toy.ROOT / "chorus-levels", live=True, grow=True)
