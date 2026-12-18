"""Exercise the delivery boundary without writing to the real website."""
import json
from pathlib import Path
import tempfile
import unittest
from shutil import copytree, copy2, ignore_patterns

from mendel.experiment import ROOT, validate, load
from pandora.ship import deliver, seed, ship, write_pages


class Site(unittest.TestCase):
    def test_share_only_after_build(self):
        from unittest.mock import patch
        from types import SimpleNamespace
        from pandora.ship import command
        for mode, status in (("check", 0), ("build", 1), ("build", 0)):
            with patch("subprocess.run"), patch("subprocess.call", return_value=status), \
                    patch("pandora.exchange.sync") as sync:
                self.assertEqual(command(SimpleNamespace(mode=mode, source=None, title=None)), status)
                self.assertEqual(sync.call_count, int(mode == "build" and status == 0))

    def test_embedded_data(self):
        from argiope.site import express
        key = "site-volume-colonies"
        g = load(ROOT/f"experiments/site/{key}.json")
        layout = (ROOT/f"argiope/instruments/{key}.tpl").read_text(encoding="utf8")
        g["measurements"]["locus"] = "[1,2,3]"
        self.assertIn("const locus=[1,2,3]", express(g, "volume/colonies.html", layout))
        for value in ('"</ScRiPt><script>"', '[1];alert(1)'):
            g["measurements"]["locus"] = value
            with self.assertRaises(ValueError):
                express(g, "volume/colonies.html", layout)

    def test_entire_site_from_sources(self):
        from unittest.mock import patch
        from mendel.page import target
        read = Path.read_text

        def source_only(path, *args, **kwargs):
            if path.is_relative_to(ROOT/"docs"):
                self.assertNotEqual(path.suffix, ".html")
                self.assertNotIn(path.name, {"pages.json", "pages.js", "catalog.json"})
            return read(path, *args, **kwargs)

        with patch.object(Path, "read_text", source_only):
            files = deliver()
        routes = [p["path"] for p in json.loads(files["pages.json"])["pages"]]
        self.assertEqual(len(routes), len(set(routes)))
        self.assertEqual({target(p) for p in routes}, {p for p in files if p.endswith(".html")})
        studies = json.loads(files["argiope/catalog.json"])["experiments"]
        ids = {s["genome"]["id"] for s in studies}
        self.assertEqual(len(ids), len(studies))
        for index in ("index.html", "argiope/index.html"):
            self.assertEqual(files[index].count('data-study="'), len(ids))
        for s in studies:
            validate(s["genome"], s["genome"]["id"], ROOT)
            self.assertTrue(s["genome"]["related"] and s["comparisons"])
            self.assertIn(s["play"], files)
            self.assertIn(s["lab"], files)
            self.assertNotEqual(s["play"], s["lab"])
        for alias in ("catalog/frankenstein/", "sphero/"):
            self.assertIn(alias, routes)
            self.assertIn(alias+"index.html", routes)


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for folder in ("experiments", "argiope"):
            copytree(ROOT/folder, self.root/folder, ignore=ignore_patterns("instruments","site","__pycache__"))
        for folder in ("docs/style/cards","docs/argiope"):
            copytree(ROOT/folder, self.root/folder, ignore=ignore_patterns("*.html", "catalog.json"))
        config = load(ROOT/"argiope/site.json")
        config["instruments"] = {"site-index":"index.html", "site-volume-smooth":"volume/smooth.html"}
        config["order"] = ["", "volume/smooth.html", *[row["path"] for row in config["native"]]]
        from argiope.bench import LIVE
        # A small checkout keeps the dependent toys registered, just as a full build does.
        related = {ref for p in (self.root/"experiments").glob("*.json")
                   for ref in load(p).get("related", [])}
        for key, path in load(ROOT/"argiope/site.json")["instruments"].items():
            if (path in LIVE.values() or key in related) and key not in config["instruments"]:
                config["instruments"][key] = path
                genome = load(ROOT/f"experiments/site/{key}.json")
                config["order"].extend(row["path"] for row in genome["routes"])
        (self.root/"argiope/site.json").write_text(json.dumps(config))
        sources = {"docs/pages.json","docs/frankenbolt/heading-data.js","docs/frankenbolt/heading-law.js"}
        sources.update(["docs/recursive-hive/discover.js", "docs/recursive-hive/core.js",
                        "docs/style/hero.js","docs/style/site.js","docs/style/pyro.js",
                        "docs/style/pin.js","docs/volume/smooth-program.js"])
        for key in config["instruments"]:
            sources.update([f"experiments/site/{key}.json",f"argiope/instruments/{key}.tpl"])
            import posixpath
            from urllib.parse import urlsplit
            for script in load(ROOT/f"experiments/site/{key}.json")["scripts"]:
                url = urlsplit(script)
                if not url.scheme and not url.netloc:
                    sources.add(posixpath.normpath("docs/"+posixpath.dirname(config["instruments"][key])+"/"+url.path))
        for path in (self.root/"experiments").glob("*.json"):
            sources.update(load(path)["sources"])
        for src in sources:
            target = self.root/src
            target.parent.mkdir(parents=True, exist_ok=True)
            copy2(ROOT/src, target)
        self.genome = self.root/"experiments/slow-link.json"
        self.g = load(self.genome)
        self.body = self.root/"argiope/research-body.json"
        # This small checkout has its own connected comparison fixture.
        self.fixture_ids = [p.stem for p in (self.root/"experiments").glob("*.json")
                            if load(p)["phase"] == "ship"]
        self.fixture_ids += [k for k in config["instruments"] if k != "site-index"]
        self.compare()

    def compare(self, *extra):
        data = load(self.body)
        data["groups"] = [dict(id="pair-"+str(i), members=["slow-link", key],
                               question="Which input changes the first visible motion?",
                               check="Reverse the input and repeat the same trial.")
                          for i,key in enumerate([*self.fixture_ids,*extra]) if key != "slow-link"]
        self.body.write_text(json.dumps(data))

    def test_clean_build_and_intervention(self):
        (self.root/"docs/pages.json").unlink()
        genome = self.root/"experiments/site/site-volume-smooth.json"
        g = load(genome)
        g["initial"]["gain"] = "94"
        g["fields"]["h1"] = "<script>unsafe()</script>"
        genome.write_text(json.dumps(g))
        ship(root=self.root)
        page = self.root/"docs/volume/smooth.html"
        html = page.read_text(encoding="utf8")
        self.assertIn('value="94" id="gain"', html)
        self.assertIn('&lt;script&gt;unsafe()', html)
        self.assertTrue((self.root/"docs/index.html").exists())
        lab = self.root/"docs/argiope/site-volume-smooth.html"
        self.assertIn("gain = 94", lab.read_text(encoding="utf8"))
        page.write_text("uncommitted author edits")
        with self.assertRaisesRegex(ValueError,"unshipped edits"):
            ship(root=self.root)

    def test_new_record_gets_an_evidence_toy(self):
        key = "fresh-comparison"
        study = dict(self.g, id=key, instrument="record", initial={})
        (self.root/f"experiments/{key}.json").write_text(json.dumps(study))
        with self.assertRaisesRegex(ValueError, "fresh-comparison"):
            deliver(self.root)
        self.compare(key)
        files = deliver(self.root)
        html = files[f"argiope/play.{key}.html"]
        self.assertIn('"kind": "match"', html)
        self.assertIn(f"play.{key}.html", files[f"argiope/{key}.html"])

    def test_reject_invalid_instrument(self):
        path = self.root/"experiments/site/site-volume-smooth.json"
        for field in ("routes", "initial", "scripts", "fields"):
            g = load(path)
            g[field] = {"routes":[{"path":"../escape.html"}], "initial":{"gain":"0 onclick=x"},
                        "scripts":[], "fields":{}}[field]
            path.write_text(json.dumps(g))
            with self.assertRaises(ValueError):
                deliver(self.root)
            copy2(ROOT/path.relative_to(self.root), path)

    def test_experiment_writer(self):
        path = "volume/smooth.html"
        html = (ROOT/"docs"/path).read_text(encoding="utf8").replace("When a line remembers", "A new run")
        write_pages({path: html}, root=self.root)
        g = load(self.root/"experiments/site/site-volume-smooth.json")
        self.assertEqual(g["fields"]["h1"], "A new run")
        self.assertEqual(html, (self.root/"docs"/path).read_text(encoding="utf8"))
        with self.assertRaises(ValueError):
            write_pages({"../escape.html": html}, root=self.root)

    def test_roles_reach_the_marks(self):
        from bodygen.brief import describe
        from escher.illustrate import render
        from bodygen.davinci import plan
        drawings = []
        for a,b in (("fish","spider"),("spider","fish")):
            sentence = f"The {b} is approached by the {a}."
            self.g["graphics"] = dict(sentence=sentence)
            self.genome.write_text(json.dumps(self.g))
            files = deliver(self.root)
            studies = json.loads(files["argiope/catalog.json"])["experiments"]
            art = next(s["illustration"] for s in studies if s["genome"]["id"]=="slow-link")
            self.assertEqual(art["examples"][0]["id"], "fly-passive")
            explicit = dict(subject=a, relation="approach", partner=b, alt=sentence)
            control = plan(dict(self.g, graphics=explicit))
            self.assertEqual(art["plan"], control)
            self.assertEqual(files[art["path"]], render(control, sentence))
            drawings.append(files[art["path"]].split("</title>")[-1])
        self.assertNotEqual(*drawings)
        with self.assertRaisesRegex(ValueError, "which relation"):
            validate(dict(self.g, graphics={"sentence":"Fish never approaches spider."}),
                     "slow-link", self.root)

    def test_shared_question_and_conflict(self):
        from bodygen.brief import describe
        import subprocess
        import sys
        path = self.root/"argiope/phrases.json"
        lessons = load(path)
        row = lessons.pop("fly-passive")
        requests = {"x":"Fish is approached by spider", "y":"Book is approached by bug",
                    "z":"A spider approaches a fish."}

        def restart():
            path.write_text(json.dumps(lessons))
            script = ("from bodygen.brief import describe; import json, sys; from pathlib import Path; "
                      "print(json.dumps(describe(Path(sys.argv[1]), json.load(sys.stdin))))")
            return json.loads(subprocess.check_output([sys.executable, "-c", script, str(self.root)],
                              input=json.dumps(requests), text=True, cwd=ROOT))

        cold = restart()
        self.assertEqual(list(cold["questions"].values()), [["x","y"]])
        self.assertEqual(set(cold["answers"]), {"z"})
        lessons["fly-passive"] = row
        warm = restart()
        self.assertFalse(warm["questions"])
        self.assertEqual([warm["answers"][k]["graphics"]["subject"] for k in requests],
                         ["spider","bug","spider"])
        lessons["opposite"] = dict(row, sentence="Fly is approached by lamp.")
        conflict = restart()
        self.assertEqual(conflict["answers"], cold["answers"])
        self.assertEqual(list(conflict["questions"].values()), [["x","y"]])
        for name in ("fly-passive","opposite"):
            self.assertIn(name, next(iter(conflict["questions"])))
        self.assertTrue(describe(self.root, {"x":"Bird approaches lamp"})["questions"])

    def test_artists(self):
        from hashlib import sha256
        from xml.etree import ElementTree
        art = "argiope/illustrations/slow-link.svg"
        baseline = deliver(self.root)
        self.g["graphics"]["alt"] = 'Ring "<script>" & delay'
        self.g["initial"].update(cells=12, slow=True)
        self.genome.write_text(json.dumps(self.g))
        files = deliver(self.root)
        self.assertNotEqual(baseline[art], files[art])
        root = ElementTree.fromstring(files[art])
        self.assertEqual(root[0].text, self.g["graphics"]["alt"])
        receipt = next(s for s in json.loads(files["argiope/catalog.json"])["experiments"]
                       if s["genome"]["id"]=="slow-link")["illustration"]
        self.assertEqual(len(receipt["plan"]["pieces"]), 13)
        self.assertTrue(receipt["plan"]["delay"])
        self.assertEqual(receipt["sha256"], sha256(files[art].encode()).hexdigest())
        for path in ("index.html","argiope/index.html","argiope/slow-link.html"):
            prefix = "" if path=="index.html" else "../"
            self.assertIn(f'src="{prefix}{art}"', files[path])
            self.assertIn("&lt;script&gt;", files[path])
            self.assertNotIn('Ring "<script>', files[path])
        ship(root=self.root)
        path = self.root/"docs"/art
        path.write_text("<svg/>")
        with self.assertRaisesRegex(ValueError,"refusing to overwrite"):
            ship(root=self.root)
        path.unlink()
        with self.assertRaisesRegex(ValueError,"stale delivery"):
            ship(check=True,root=self.root)

    def test_graphic_brief(self):
        from mendel.experiment import draft, FORMS
        from escher.illustrate import PENS
        self.assertEqual(FORMS, set(PENS)|{"shell"})
        source = self.g["sources"][0]
        brief = draft("pending","Pending",source)["graphics"]
        validate(self.g | dict(phase="draft",graphics=brief),"slow-link",self.root)
        for b in (brief, None, self.g["graphics"] | dict(subject="../other"),
                  self.g["graphics"] | dict(svg="<script>")):
            with self.assertRaisesRegex(ValueError,"graphics"):
                validate(self.g | dict(graphics=b),"slow-link",self.root)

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
        for path in ("index.html", "argiope/index.html"):
            library = (self.root/"docs"/path).read_text(encoding="utf8")
            self.assertNotIn("<script>bad()", library)
            self.assertIn(r"\u003cscript>bad()", library)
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

    def test_home_tracks_library_after_capture(self):
        from argiope.capture import capture
        self.g.update(id="extra-clock", title="Temporary clock")
        extra = self.genome.parent/"extra-clock.json"
        extra.write_text(json.dumps(self.g))
        self.compare("extra-clock")
        files = deliver(self.root)
        home = files["index.html"]
        self.assertIn("Temporary clock", home)
        self.assertIn('href="volume/smooth.html" data-terms=', home)
        self.assertNotIn('href="../', home)
        genome = load(self.root/"experiments/site/site-index.json")
        capture("site-index", home, genome["routes"], self.root)
        self.assertEqual(deliver(self.root)["index.html"], home)
        self.g["phase"] = "draft"
        extra.write_text(json.dumps(self.g))
        self.compare()
        updated = deliver(self.root)
        for path in ("index.html", "argiope/index.html"):
            self.assertNotIn("Temporary clock", updated[path])

    def test_second_expression(self):
        self.g.update(id="other-clock",title="Another clock")
        (self.genome.parent/"other-clock.json").write_text(json.dumps(self.g))
        self.compare("other-clock")
        out = deliver(self.root)
        self.assertIn("argiope/play.other-clock.html",out)
        self.assertIn("argiope/other-clock.html",out)
        self.assertIn("Another clock",out["argiope/index.html"])
        self.assertIn('href="argiope/play.other-clock.html" data-study="other-clock"', out["index.html"])
