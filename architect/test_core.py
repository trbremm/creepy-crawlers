import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import core


class MapTests(unittest.TestCase):
    def setUp(self):
        self.genome = core.read(core.HOME/"genome.json")
        self.target = "volumes/a.py"
        self.files = {
            self.target: b"from . import b",
            "volumes/b.py": b"from .a import f as g",
            "volumes/test_other.py": b"from . import b as z\nclass Case:\n def test_run(self): pass",
            "volumes/check_a.py": b"import a\n__import__('hidden')",
            "other/a.py": b"",
        }
        self.files = {p: dict(sha=core.digest(d), **core.scan(d, p)) for p,d in self.files.items()}
        self.reverse = core.links(self.files)

    def plan(self, **options):
        return core.compile_plan(self.genome | options, self.target, self.files, self.reverse, [])

    def test_cycle_alias_and_scope(self):
        plan = self.plan()
        self.assertEqual(plan["argv"], [["python","-S","-m","unittest","volumes.test_other"]])
        self.assertEqual(plan["suites"]["volumes/test_other.py"],
                         [self.target, "volumes/b.py", "volumes/test_other.py"])
        self.assertEqual(self.plan(reach="direct")["argv"], [])
        self.assertEqual(plan["possible_script_consumers"], {"volumes/check_a.py": {self.target: 1}})
        self.assertEqual(self.files["volumes/check_a.py"]["dynamic"], [2])
        self.assertNotIn("other/a.py", self.reverse)

    def test_reject(self):
        for options in (dict(steps=["exec"]), dict(reach="all"), dict(evidence="elsewhere")):
            with self.assertRaises(ValueError):
                self.plan(**options)
        with self.assertRaises(ValueError):
            core.compile_plan(self.genome, "../a.py", self.files, self.reverse, [])
        self.assertIn("error", core.scan(b"if", "bad.py"))

    def test_stale(self):
        report = dict(sha256={self.target:"different"}, head="x", scope="test", suites={})
        self.assertEqual(core.replay_status(self.files, report)["status"], "stale")
        self.assertTrue(all(r["status"] == "stale" for r in core.contracts({})))

    def test_incremental(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            a, b = root/"a.py", root/"b.py"
            a.write_text("import b")
            with patch.object(core,"ROOT",root), patch.object(core,"CACHE",root/"map.json"), \
                 patch.object(core,"git",return_value="a.py\0b.py\0"):
                files, d = core.observe()
                self.assertEqual(d["parsed"], 1)
                self.assertIn("b.py", d["errors"])
                self.assertFalse(core.links(files))
                b.write_text("pass")
                files, d = core.observe()
                self.assertEqual(d["parsed"], 1)
                self.assertEqual(core.links(files)["b.py"], {"a.py":1})
                self.assertEqual(core.observe()[1]["parsed"], 0)
                a.write_text("import c")
                b.unlink()
                files, d = core.observe()
                self.assertEqual(d["changed_python"], ["a.py"])
                self.assertEqual(d["removed"], ["b.py"])
                self.assertFalse(core.links(files))

    def test_worktree(self):
        result = core.query("plan", "volumes/relations.py")
        self.assertIn("CUT", result["direct_contracts"])
        self.assertIn("volumes/test_robot.py", result["suites"])
        self.assertIn("volumes/check_relation_volume.py", result["standalone"])
        self.assertIn("volumes/check_relations_page.py", result["standalone"])
        self.assertEqual(result["argv"][0][-1], "volumes.test_relations")
        self.assertTrue(all(r["status"] == "located" for r in result["contracts"]))
