import unittest
from unittest.mock import Mock

from .catalog import catalog, reply, search
from .steampunk import SearchIndex
from .steampunk_study import measure


class SteamPunk(unittest.TestCase):
    def test_snapshot(self):
        entries = catalog()
        plain = dict(entries)
        entries.search_index = SearchIndex(entries)
        for term in "fly tree router volume check arm".split():
            hits = search(plain, term, "script")
            self.assertEqual(search(entries, term, "script"), hits)
            for page in range(1, (len(hits) + 7) // 8 + 2):
                message = f"find {term} scripts page {page}"
                indexed = reply(entries, message)
                ordinary = reply(plain, message)
                self.assertEqual(indexed, ordinary)
                if len(indexed[1]) == 8:
                    preview = reply(entries, "show 8", indexed[1])
                    self.assertEqual(preview, reply(plain, "show 8", ordinary[1]))
                    self.assertIn(hits[page * 8 - 1].name, preview[0])
        for query in ("", "FLY board", "pandora", "no-such-thing", "research"):
            self.assertEqual(search(entries, query), search(plain, query))

    def test_counter(self):
        meter = Mock()
        meter.read_text.side_effect = ["100", "250100", "400", "20"]
        entries = catalog()
        reading, _ = measure(entries, ["find fly scripts"], True, meter)
        self.assertEqual(reading["joules"], .25)
        with self.assertRaises(ValueError):
            measure(entries, ["find fly scripts"], True, meter)
        self.assertFalse(hasattr(entries, "search_index"))
