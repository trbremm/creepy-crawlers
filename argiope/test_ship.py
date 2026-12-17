"""Exercise the delivery boundary without writing to the real website."""
import json
from pathlib import Path
import tempfile
import unittest
from shutil import copytree, copy2

from mendel.experiment import ROOT, validate, load
from pandora.ship import deliver, seed, ship


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for folder in ("experiments", "argiope"):
            copytree(ROOT/folder, self.root/folder)
        for folder in ("docs/style/cards","docs/argiope"):
            copytree(ROOT/folder, self.root/folder)
        sources = {"docs/pages.json","docs/frankenbolt/heading-data.js","docs/frankenbolt/heading-law.js"}
        for path in (self.root/"experiments").glob("*.json"):
            sources.update(load(path)["sources"])
        for src in sources:
            target = self.root/src
            target.parent.mkdir(parents=True, exist_ok=True)
            copy2(ROOT/src, target)
        self.genome = self.root/"experiments/slow-link.json"
        self.g = load(self.genome)

    def test_bad_inputs(self):
        for bad in (dict(version=2),dict(id="../test"),dict(instrument="script"),
                    dict(sources=["../x"]),dict(control=""),dict(initial={}),
                    dict(initial=dict(cells=7,slow=False,speed=1)),dict(claims=[["missing"]])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(self.g | bad,"slow-link",self.root)

    def test_reject_broken_relation_before_writing(self):
        self.genome.write_text(json.dumps(self.g | dict(related=["missing"])))
        before = (self.root/"docs/pages.json").read_bytes()
        with self.assertRaisesRegex(ValueError,"relation"):
            ship(root=self.root)
        self.assertEqual(before,(self.root/"docs/pages.json").read_bytes())

    def test_stale_and_rebuild(self):
        ship(root=self.root)
        ship(check=True,root=self.root)
        p = self.root/self.g["sources"][0]
        p.write_text("changed evidence")
        with self.assertRaisesRegex(ValueError,"stale delivery"):
            ship(check=True,root=self.root)
        self.g["initial"]["cells"] = 12
        self.g["title"] = "<script>bad()</script>"
        self.genome.write_text(json.dumps(self.g))
        ship(root=self.root)
        ship(check=True,root=self.root)
        page = (self.root/"docs/volume/checkerboard.html").read_text(encoding="utf8")
        self.assertIn('value="12"',page)
        self.assertNotIn("<script>bad()",page)
        self.assertIn("&lt;script&gt;",page)

    def test_draft_does_not_publish(self):
        before = deliver(self.root)
        path = seed(self.root/self.g["sources"][0],"Unreviewed idea",self.root)
        self.assertEqual(load(path)["phase"],"draft")
        self.assertEqual(before,deliver(self.root))
        with self.assertRaises(FileExistsError):
            seed(self.root/self.g["sources"][0],"Overwrite",self.root)

    def test_expression_without_changing_evidence(self):
        path = self.root / "argiope/genome.json"
        old = deliver(self.root)
        path.write_text(json.dumps(load(path) | dict(layout="mechanism-first")))
        new = deliver(self.root)
        self.assertEqual(old["volume/checkerboard.html"], new["volume/checkerboard.html"])
        self.assertEqual(json.loads(old["argiope/catalog.json"])["experiments"],
                         json.loads(new["argiope/catalog.json"])["experiments"])
        report = new["argiope/slow-link.html"]
        self.assertLess(report.index("Parts and connections"), report.index("What happened"))

    def test_second_expression(self):
        self.g.update(id="other-clock",title="Another clock")
        (self.genome.parent/"other-clock.json").write_text(json.dumps(self.g))
        out = deliver(self.root)
        self.assertIn("argiope/play.other-clock.html",out)
        self.assertIn("argiope/other-clock.html",out)
        self.assertIn("Another clock",out["argiope/index.html"])
