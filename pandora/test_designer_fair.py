"""The fairer designer judge replays its receipt and keeps the published lineage."""
import unittest
from .designer_fair import HOME, verify


class DesignerFair(unittest.TestCase):
    def test_replay(self):
        out = verify(HOME / "designers-fair")
        self.assertTrue(out["replayed"])
        motion = out["results"]["motion"]
        self.assertLess(motion["fair"]["loss"], motion["published"]["loss"])


if __name__ == "__main__":
    unittest.main()
