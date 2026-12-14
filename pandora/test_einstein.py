"""Regression checks for the live Einstein search path."""
import json
import unittest

from .catalog import Entry, catalog, reply, search
from .einstein import separation, spread
from .test_pandora import invoke


class Einstein(unittest.TestCase):
    def test_distance_and_admission(self):
        self.assertAlmostEqual(separation(.7, 0), .6857956149)
        self.assertLess(separation(.7, 0), .8)
        self.assertGreater(separation(.7, 2), .8)
        hits = [Entry(str(i), "script", f"one/{i}.py") for i in range(10)]
        _, flat = spread(hits, flat=True)
        ranked, adaptive = spread(hits)
        self.assertEqual(flat["admitted"], 1)
        self.assertEqual(adaptive["admitted"], 8)
        self.assertGreater(adaptive["k"], 0)
        self.assertCountEqual(ranked, hits)
        self.assertNotEqual(ranked[:8], hits[:8])

    def test_same_query_different_competition(self):
        entries = {}
        for folder in range(8):
            for i in range(10):
                name = f"branch{folder}/probe{i}.py"
                entries[name] = Entry(name, "script", name)
            trace = {}
            hits = search(entries, "probe", trace=trace)
            self.assertEqual(trace["folders"], folder + 1)
            self.assertEqual(trace["k"] == 0, folder == 7)
            self.assertCountEqual(hits, entries.values())
            self.assertEqual(hits, search(dict(reversed(list(entries.items()))), "probe"))
        entries["probe"] = Entry("probe", "script", "probe")
        entries["probe-tool"] = Entry("probe-tool", "tool", "branch0/probe0.py")
        self.assertEqual([e.name for e in search(entries, "probe")[:2]], ["probe", "probe-tool"])

    def test_catalog_pages(self):
        entries = catalog()
        for term in "fly tree router volume check arm".split():
            with self.subTest(term=term):
                hits = search(entries, term, "script")
                expected = [e.name for e in entries.values() if e.kind == "script"
                            and term in (e.name + " " + e.description).lower()]
                pages = []
                for i in range(0, len(hits), 8):
                    _, choices = reply(entries, f"{term} scripts page {1+i//8}")
                    pages.extend(choices)
                self.assertEqual(pages, [e.name for e in hits])
                self.assertCountEqual(pages, expected)
        if "ribbon/tree/geom.py" in entries:
            result = invoke("list", "tree", "--kind", "script", "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            names = [e["name"] for e in json.loads(result.stdout)]
            _, choices = reply(entries, "find tree scripts")
            self.assertEqual(names[:8], choices)
            self.assertIn(choices[-1], reply(entries, f"show {len(choices)}", choices)[0])
